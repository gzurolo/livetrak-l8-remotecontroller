//! Which addresses the app accepts: http in the local network, .local names and localhost.
use std::net::Ipv4Addr;

pub const PORT: u16 = 8088;

#[derive(Clone, Debug, PartialEq, serde::Serialize, serde::Deserialize)]
pub struct Ziel {
    pub host: String,
    pub port: u16,
}

pub fn privat(ip: Ipv4Addr) -> bool {
    ip.is_private() || ip.is_loopback()
}

impl Ziel {
    /// Reads "192.168.1.5", "mac.local:8088" or the whole link from the QR code.
    pub fn lies(text: &str) -> Option<(Ziel, Option<String>)> {
        let t = text.trim();
        let klein = t.to_ascii_lowercase();
        let rest = if klein.starts_with("http://") {
            &t[7..]
        } else if t.contains("://") {
            return None;
        } else {
            t
        };
        let (vorn, anker) = rest.split_once('#').map_or((rest, None), |(a, b)| (a, Some(b)));
        let wirt = vorn.strip_suffix('/').unwrap_or(vorn);
        let (host, port) = match wirt.split_once(':') {
            Some((h, p)) if !p.is_empty() && p.bytes().all(|b| b.is_ascii_digit()) => (h, p.parse().ok().filter(|p| *p > 0)?),
            Some(_) => return None,
            None => (wirt, PORT),
        };
        let host = host.to_ascii_lowercase();
        let gut = match host.parse::<Ipv4Addr>() {
            Ok(ip) => privat(ip),
            Err(_) => host == "localhost" || name_local(&host),
        };
        let code = match anker {
            None | Some("") => None,
            Some(c) if ist_code(c) => Some(c.to_string()),
            Some(_) => return None,
        };
        gut.then_some((Ziel { host, port }, code))
    }

    pub fn ip(&self) -> Option<Ipv4Addr> {
        if self.host == "localhost" { Some(Ipv4Addr::LOCALHOST) } else { self.host.parse().ok() }
    }

    pub fn url(&self, code: Option<&str>) -> String {
        format!("http://{}:{}/{}", self.host, self.port, code.map(|c| format!("#{c}")).unwrap_or_default())
    }

    pub fn anzeige(&self) -> String {
        if self.port == PORT { self.host.clone() } else { format!("{}:{}", self.host, self.port) }
    }
}

fn name_local(h: &str) -> bool {
    h.strip_suffix(".local").is_some_and(|n| {
        !n.is_empty() && h.len() < 254 && n.split('.').all(|t| !t.is_empty() && !t.starts_with('-') && t.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-'))
    })
}

pub fn ist_code(c: &str) -> bool {
    c.len() == 6 && c.bytes().all(|b| b.is_ascii_digit())
}

#[cfg(test)]
mod tests {
    use super::*;
    fn host(t: &str) -> Option<String> {
        Ziel::lies(t).map(|(z, c)| format!("{}:{}{}", z.host, z.port, c.map(|c| format!("#{c}")).unwrap_or_default()))
    }
    #[test]
    fn gute() {
        for (a, b) in [
            ("192.168.1.5", "192.168.1.5:8088"), (" 10.0.2.2:9000 ", "10.0.2.2:9000"),
            ("http://172.16.0.9:8088/#123456", "172.16.0.9:8088#123456"), ("HTTP://Mein-Mac.local/", "mein-mac.local:8088"),
            ("localhost", "localhost:8088"), ("127.0.0.1:1", "127.0.0.1:1"),
        ] { assert_eq!(host(a).as_deref(), Some(b), "{a}"); }
    }
    #[test]
    fn schlechte() {
        for a in ["", "8.8.8.8", "172.32.0.1", "100.64.0.1", "https://192.168.1.5", "example.com", "http://192.168.1.5@example.com/",
            "192.168.1.5/pfad", "192.168.1.5:0", "192.168.1.5:99999", "192.168.1.5:+80", "192.168.001.5", "0xC0A80105", "3232235781", ".local", "a..local", "x.local.example.com",
            "http://192.168.1.5:8088/#12345", "javascript:alert(1)", "[::1]:8088", "file:///etc/passwd", "a b.local", "192.168.1.5?x"] {
            assert_eq!(host(a), None, "{a}");
        }
    }
}
