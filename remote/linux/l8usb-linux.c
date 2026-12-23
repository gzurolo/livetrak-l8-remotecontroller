// EXPERIMENTAL, never tried on a real mixer. Linux version of ../l8usb.c.
// Small bridge to the L-8 (needs the custom firmware). Line by line over stdin/stdout:
//  "r <address hex> <length>"  reads mixer memory, answer "d <hex>"
//  "s <wIndex> <wValue>"       sends a command, answer "k <accepted> <executed>"
//  Error: "e <text>". Device gone: "e weg"
// Talks to the kernel directly (usbfs), so no library is needed. It only sends the same two vendor requests
// as the Mac version. It claims no interface and detaches no driver, so the sound driver keeps the mixer.
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/ioctl.h>
#include <unistd.h>
#include <linux/usbdevice_fs.h>
#ifndef SYS_USB
#define SYS_USB "/sys/bus/usb/devices"
#endif
#ifndef DEV_USB
#define DEV_USB "/dev/bus/usb"
#endif
static int dev = -1;

static void close_device(void) { if (dev >= 0) close(dev); dev = -1; }

// Reads one line from a sysfs file of a device, without the line break
static int attribute(const char *name, const char *file, char *out, int size) {
  char p[512];
  if (snprintf(p, sizeof p, SYS_USB "/%s/%s", name, file) >= (int)sizeof p) return 0;
  FILE *f = fopen(p, "re");
  if (!f) return 0;
  int ok = fgets(out, size, f) != NULL;
  fclose(f);
  if (ok) out[strcspn(out, "\n")] = 0;
  return ok;
}

// Finds a Zoom device (vendor 1686) called "L-8". Returns 0 or an errno value, ENODEV if there is none.
static int open_device(void) {
  int result = ENODEV;
  DIR *d = opendir(SYS_USB);
  if (!d) return ENODEV;
  for (struct dirent *e; dev < 0 && (e = readdir(d));) {
    char vendor[16], product[128], bus[16], num[16], p[512];
    int b, n;
    if (e->d_name[0] == '.' || strchr(e->d_name, ':')) continue;
    if (!attribute(e->d_name, "idVendor", vendor, sizeof vendor) || strcmp(vendor, "1686")) continue;
    if (!attribute(e->d_name, "product", product, sizeof product) || strcmp(product, "L-8")) continue;
    if (!attribute(e->d_name, "busnum", bus, sizeof bus) || !attribute(e->d_name, "devnum", num, sizeof num)) continue;
    if (sscanf(bus, "%d", &b) != 1 || sscanf(num, "%d", &n) != 1) continue;
    snprintf(p, sizeof p, DEV_USB "/%03d/%03d", b, n);
    dev = open(p, O_RDWR | O_CLOEXEC);
    if (dev < 0) result = errno == ENOENT ? ENODEV : errno;
  }
  closedir(d);
  return dev >= 0 ? 0 : result;
}

// One vendor request to the device, always reading. Returns 0 or an errno value.
static int request(int req, int val, int idx, int len, unsigned char *b, int *got) {
  int r;
  *got = 0;
  if (dev < 0 && (r = open_device())) return r;
  struct usbdevfs_ctrltransfer q = {.bRequestType = 0xC0, .bRequest = req, .wValue = val, .wIndex = idx, .wLength = len, .timeout = 1000, .data = b};
  int n = ioctl(dev, USBDEVFS_CONTROL, &q);
  if (n >= 0) { *got = n; return 0; }
  r = errno;
  if (r != EPIPE) close_device(); // EPIPE: the mixer refused the request, but it is still there
  return r == ESHUTDOWN || r == ENOENT ? ENODEV : r;
}

static unsigned le(const unsigned char *b) { return b[0] | b[1] << 8 | b[2] << 16 | (unsigned)b[3] << 24; }

int main(void) {
  char z[128];
  unsigned char b[64];
  unsigned a, c;
  int g;
  setvbuf(stdout, NULL, _IOLBF, 0);
  while (fgets(z, sizeof z, stdin)) {
    int r;
    // Same limits as the Mac version: only mixer memory, and from version 1.48 on the internal memory with MONITOR OUT
    if (sscanf(z, "r %x %u", &a, &c) == 2 && c >= 1 && c <= 63 && ((a >= 0xC0400000 && a <= 0xC0800000 - c) || (a >= 0xC0810000 && a <= 0xC0820000 - c))) {
      r = request(0x4C, a & 0xffff, (a >> 16) - 0xC040, c, b, &g);
      if (!r && g == (int)c) { printf("d "); for (unsigned i = 0; i < c; i++) printf("%02x", b[i]); puts(""); continue; }
    } else if (sscanf(z, "s %u %u", &a, &c) == 2 && a <= 0xffff && c <= 0xffff) {
      r = request(0x4D, c, a, 12, b, &g);
      if (!r && g == 12 && le(b + 8) == 0x3252384c) { printf("k %u %u\n", le(b), le(b + 4)); continue; }
    } else { puts("e unbekannt"); continue; }
    if (r == ENODEV) puts("e weg");
    else if (r == EACCES || r == EPERM) puts("e No access to the mixer. Install the udev rule, see remote/linux/README.md");
    else printf("e e0%06x %d\n", r, g); // the server takes e0... as "the mixer does not answer"
  }
  close_device();
  return 0;
}
