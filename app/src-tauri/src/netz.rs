//! Recognising the remote and finding it again. The code is only sent to devices that show the L-8 page.
use crate::adresse::{privat, Ziel};
use std::{net::{Ipv4Addr, SocketAddr}, sync::Arc, time::Duration};
use tokio::{io::{AsyncReadExt, AsyncWriteExt}, net::TcpStream, sync::Semaphore, time::timeout};

#[derive(Debug, PartialEq, Clone, Copy)]
pub enum Antwort { L8, Fremd, Keine }

/// A short GET; reads at most the first 16 KB and stops as soon as `genug` is satisfied.
async fn hole(ip: Ipv4Addr, ziel: &Ziel, pfad: &str, kopf: &str, frist: Duration, genug: impl Fn(&str) -> bool) -> Option<String> {
    timeout(frist, async {
        let mut s = TcpStream::connect(SocketAddr::from((ip, ziel.port))).await.ok()?;
        let frage = format!("GET {pfad} HTTP/1.1\r\nHost: {}:{}\r\n{kopf}Connection: close\r\n\r\n", ziel.host, ziel.port);
        s.write_all(frage.as_bytes()).await.ok()?;
        let (mut alles, mut b) = (Vec::new(), [0u8; 2048]);
        loop {
            let n = s.read(&mut b).await.ok()?;
            alles.extend_from_slice(&b[..n]);
            let t = String::from_utf8_lossy(&alles);
            if n == 0 || alles.len() > 16384 || genug(&t) { return Some(t.into_owned()); }
        }
    }).await.ok().flatten()
}

fn status(t: &str) -> Option<u16> {
    t.strip_prefix("HTTP/1.").and_then(|r| r.get(2..5)).and_then(|s| s.parse().ok())
}

pub async fn aufloesen(z: &Ziel) -> Option<Ipv4Addr> {
    if let Some(ip) = z.ip() { return Some(ip); }
    let l = timeout(Duration::from_secs(3), tokio::net::lookup_host((z.host.as_str(), z.port))).await.ok()?.ok()?;
    l.filter_map(|a| match a { SocketAddr::V4(v) => Some(*v.ip()), _ => None }).find(|ip| privat(*ip))
}

pub async fn erkenne(ip: Ipv4Addr, z: &Ziel, frist: Duration) -> Antwort {
    match hole(ip, z, "/", "", frist, |t| t.contains("</title>")).await {
        Some(t) if status(&t) == Some(200) && t.contains("<title>L-8</title>") => Antwort::L8,
        Some(t) if !t.is_empty() => Antwort::Fremd,
        _ => Antwort::Keine,
    }
}

/// Asks for the state once and hangs up after the status line. Changes nothing.
pub async fn code_status(ip: Ipv4Addr, z: &Ziel, code: &str) -> Option<u16> {
    let t = hole(ip, z, "/stand", &format!("X-L8-Code: {code}\r\n"), Duration::from_secs(4), |t| t.contains("\r\n")).await?;
    status(&t)
}

/// This device's own network, at most 254 addresses. Mobile data and VPN are left out.
fn eigenes_netz(alt: Option<Ipv4Addr>) -> Option<(u32, u32)> {
    if_addrs::get_if_addrs().unwrap_or_default().into_iter()
        .filter(|i| ["wlan", "swlan", "ap", "eth", "en"].iter().any(|n| i.name.starts_with(n)))
        .filter_map(|i| match i.addr {
            if_addrs::IfAddr::V4(v) if v.ip.is_private() && v.netmask != Ipv4Addr::BROADCAST => Some(bereich(v.ip, v.netmask, alt)),
            _ => None,
        })
        .min_by_key(|(von, bis)| !alt.is_some_and(|a| (*von..=*bis).contains(&u32::from(a))))
}

fn bereich(eigen: Ipv4Addr, maske: Ipv4Addr, alt: Option<Ipv4Addr>) -> (u32, u32) {
    let (eigen, maske) = (u32::from(eigen), u32::from(maske));
    // In large networks only the /24 around the old address if it belongs to it, otherwise around our own.
    let mitte = alt.map(u32::from).filter(|a| a & maske == eigen & maske).unwrap_or(eigen);
    let m = maske | 0xffff_ff00;
    let netz = mitte & m;
    (netz + 1, (netz | !m).saturating_sub(1).max(netz + 1))
}

/// Searches our own network for the L-8 page.
pub async fn suche(alt: Option<Ipv4Addr>, port: u16) -> Vec<Ziel> {
    let platz = Arc::new(Semaphore::new(64));
    let laeufe: Vec<_> = eigenes_netz(alt).into_iter().flat_map(|(von, bis)| von..=bis).map(|n| {
        let platz = platz.clone();
        tokio::spawn(async move {
            let _p = platz.acquire_owned().await.ok()?;
            let ip = Ipv4Addr::from(n);
            let z = Ziel { host: ip.to_string(), port };
            (privat(ip) && erkenne(ip, &z, Duration::from_millis(1200)).await == Antwort::L8).then_some(z)
        })
    }).collect();
    let mut gefunden = vec![];
    for l in laeufe { if let Ok(Some(z)) = l.await { gefunden.push(z); } }
    gefunden
}

#[cfg(test)]
mod tests {
    use super::*;
    fn b(e: &str, m: &str, a: Option<&str>) -> String {
        let (v, n) = bereich(e.parse().unwrap(), m.parse().unwrap(), a.map(|a| a.parse().unwrap()));
        format!("{}-{}", Ipv4Addr::from(v), Ipv4Addr::from(n))
    }
    #[test]
    fn netze() {
        assert_eq!(b("192.168.1.7", "255.255.255.0", None), "192.168.1.1-192.168.1.254");
        assert_eq!(b("192.168.1.7", "255.255.255.0", Some("192.168.9.2")), "192.168.1.1-192.168.1.254");
        assert_eq!(b("10.0.3.7", "255.255.0.0", Some("10.0.9.2")), "10.0.9.1-10.0.9.254");
        assert_eq!(b("10.0.3.7", "255.255.0.0", Some("10.1.9.2")), "10.0.3.1-10.0.3.254");
        assert_eq!(b("172.20.10.3", "255.255.255.240", None), "172.20.10.1-172.20.10.14");
    }
}
