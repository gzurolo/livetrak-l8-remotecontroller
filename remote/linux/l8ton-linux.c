// EXPERIMENTAL, never tried on a real mixer. Linux version of ../l8ton.m.
// Spectrum of the L-8 channels for the EQ view. Listens to the USB audio of the L-8 (before low cut and EQ) through ALSA,
// only calculates levels per band, stores nothing. The mixer must be set to MIXER > AUDIO I/F > iOS (class compliant).
//  stdin:  "k 0 6"  wanted channels 0-7, empty = none.   End of input ends the program.
//  stdout: "s <channel> <sample rate> <121 levels in dB, 20 Hz to 20 kHz in 1/12 octaves>"
//          or "e rate|stumm|kein" (sample rate, silent, none: the reason is written to stderr)
//  Build: cc -O2 -o l8ton-linux l8ton-linux.c -lasound -lm
#define _GNU_SOURCE
#include <alsa/asoundlib.h>
#include <errno.h>
#include <math.h>
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#define RING 32768
#define INPUTS 12
#define NB 121
#define PI 3.14159265358979323846

static float ring[INPUTS][RING];
static unsigned long long pos, last;
static snd_pcm_t *pcm;
static snd_pcm_format_t format;
static unsigned rate, inputs, wanted;
static int still;
static char message[16], reason[256];
typedef struct { int n; double from, to; double *window, norm; } Stage; // long windows for low, short ones for high tones
static Stage stage[3] = {{16384, 0, 250, 0, 0}, {4096, 250, 2000, 0, 0}, {2048, 2000, 1e9, 0, 0}};

// ---- Calculation, same as in the Mac version

static void prepare(void) {
  for (int s = 0; s < 3; s++) {
    Stage *q = &stage[s];
    q->window = malloc(q->n * sizeof *q->window);
    if (!q->window) exit(1);
    for (int i = 0; i < q->n; i++) {
      q->window[i] = .5 * (1 - cos(2 * PI * i / q->n));
      q->norm += q->window[i] * q->window[i];
    }
  }
}

// Plain radix-2 FFT in place, n is a power of two
static void fft(double *re, double *im, int n) {
  static double co[8192], si[8192];
  static int have;
  if (!have) { for (int i = 0; i < 8192; i++) { co[i] = cos(2 * PI * i / 16384); si[i] = -sin(2 * PI * i / 16384); } have = 1; }
  for (int i = 1, j = 0; i < n; i++) {
    int b = n >> 1;
    for (; j & b; b >>= 1) j ^= b;
    j ^= b;
    if (i < j) { double t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; }
  }
  for (int l = 2; l <= n; l <<= 1) for (int k = 0, h = l / 2, step = 16384 / l; k < h; k++) {
    double c = co[k * step], s = si[k * step];
    for (int i = k; i < n; i += l) {
      double r = re[i + h] * c - im[i + h] * s, m = re[i + h] * s + im[i + h] * c;
      re[i + h] = re[i] - r; im[i + h] = im[i] - m; re[i] += r; im[i] += m;
    }
  }
}

// Power per band: sum over 1/6 octave around each frequency, pink noise gives a level line. b is -1 for mono channels.
static void spectrum(int a, int b, unsigned long long p, double fs, double *db) {
  static double re[16384], im[16384], sum[8194];
  double pw[NB] = {0};
  int nk = b >= 0 ? 2 : 1;
  for (int c = 0; c < nk; c++) for (int s = 0; s < 3; s++) {
    Stage *q = &stage[s];
    int n = q->n, h = n / 2;
    const float *in = ring[c ? b : a];
    for (int i = 0; i < n; i++) { re[i] = in[(p - n + i) % RING] * q->window[i]; im[i] = 0; }
    fft(re, im, n);
    sum[0] = 0;
    for (int i = 0; i < h; i++) sum[i + 1] = sum[i] + (i ? re[i] * re[i] + im[i] * im[i] : 0);
    double f0 = fs / n, g = 4 / (q->norm * n); // a full-scale sine gives 0 dB
    for (int k = 0; k < NB; k++) {
      double f = 20 * pow(2, k / 12.);
      if (f < q->from || f >= q->to) continue;
      double x = f * pow(2, -1 / 12.) / f0 + .5, y = f * pow(2, 1 / 12.) / f0 + .5;
      if (y > h) y = h;
      if (x > y) x = y;
      int ix = x, iy = y;
      double sx = sum[ix] + (ix < h ? (x - ix) * (sum[ix + 1] - sum[ix]) : 0), sy = sum[iy] + (iy < h ? (y - iy) * (sum[iy + 1] - sum[iy]) : 0);
      pw[k] += (sy - sx) * g / nk;
    }
  }
  for (int k = 0; k < NB; k++) db[k] = pw[k] < 1e-13 ? -130 : 10 * log10(pw[k]);
}

static void print_levels(int channel, double fs, const double *db) {
  printf("s %d %d", channel, (int)fs);
  for (int k = 0; k < NB; k++) printf(" %d", (int)lround(db[k]));
  putchar('\n');
}

// ---- Sound from the mixer

// Tells the website a short code and the terminal the reason, each only when it changes
static void say(const char *code, const char *why) {
  if (strcmp(code, message)) { snprintf(message, sizeof message, "%s", code); if (*code) printf("e %s\n", code); }
  if (strcmp(why, reason)) { snprintf(reason, sizeof reason, "%s", why); if (*why) fprintf(stderr, "  Spectrum: %s\n", why); }
}

static void close_sound(void) { if (pcm) snd_pcm_close(pcm); pcm = NULL; }

static int find_card(void) {
  for (int c = -1; !snd_card_next(&c) && c >= 0;) {
    char *name = NULL;
    int ok = !snd_card_get_name(c, &name) && name && strstr(name, "L-8");
    free(name);
    if (ok) return c;
  }
  return -1;
}

static void open_sound(void) {
  static const snd_pcm_format_t formats[] = {SND_PCM_FORMAT_S32_LE, SND_PCM_FORMAT_S24_3LE, SND_PCM_FORMAT_S24_LE, SND_PCM_FORMAT_S16_LE};
  char name[32];
  snd_pcm_hw_params_t *hw;
  int card = find_card(), r;
  if (card < 0) { say("kein", "no sound card called L-8. On the mixer choose MIXER > AUDIO I/F > iOS, Linux can't use the sound in the PC/Mac setting."); return; }
  snprintf(name, sizeof name, "hw:%d,0", card);
  if ((r = snd_pcm_open(&pcm, name, SND_PCM_STREAM_CAPTURE, SND_PCM_NONBLOCK)) < 0) {
    pcm = NULL;
    say("kein", r == -EBUSY ? "another program, often the sound server of the desktop, is using the inputs of the L-8. Close it or switch the L-8 off in the sound settings."
      : r == -EACCES || r == -EPERM ? "no access to the sound card. Your user may need to be in the group audio." : snd_strerror(r));
    return;
  }
  snd_pcm_hw_params_alloca(&hw);
  if ((r = snd_pcm_hw_params_any(pcm, hw)) < 0 || (r = snd_pcm_hw_params_set_access(pcm, hw, SND_PCM_ACCESS_RW_INTERLEAVED)) < 0) goto failed;
  if (snd_pcm_hw_params_get_channels_max(hw, &inputs) < 0 || inputs < INPUTS || inputs > 64) {
    close_sound();
    say("kein", "the L-8 does not offer its 12 inputs. Check MIXER > AUDIO I/F > iOS on the mixer.");
    return;
  }
  if ((r = snd_pcm_hw_params_set_channels(pcm, hw, inputs)) < 0) goto failed;
  // The rate should be the one set on the mixer (SETTING > SYSTEM > SAMPLE RATE). L8_RATE=44100 changes the preference.
  const char *e = getenv("L8_RATE");
  unsigned first = e && atoi(e) == 44100 ? 44100 : 48000;
  rate = 0;
  for (int i = 0; i < 2 && !rate; i++) {
    unsigned x = i ? 92100 - first : first;
    if (!snd_pcm_hw_params_test_rate(pcm, hw, x, 0)) rate = x;
  }
  if (!rate) { close_sound(); say("rate", "only 44.1 and 48 kHz are supported."); return; }
  if ((r = snd_pcm_hw_params_set_rate(pcm, hw, rate, 0)) < 0) goto failed;
  r = -EINVAL;
  for (unsigned i = 0; i < sizeof formats / sizeof *formats && r < 0; i++) r = snd_pcm_hw_params_set_format(pcm, hw, format = formats[i]);
  if (r < 0) goto failed;
  snd_pcm_uframes_t size = 16384, period = 512;
  if ((r = snd_pcm_hw_params_set_buffer_size_near(pcm, hw, &size)) < 0 || (r = snd_pcm_hw_params_set_period_size_near(pcm, hw, &period, 0)) < 0) goto failed;
  if ((r = snd_pcm_hw_params(pcm, hw)) < 0 || (r = snd_pcm_start(pcm)) < 0) goto failed;
  memset(ring, 0, sizeof ring);
  pos = last = 0;
  still = 0;
  return;
failed:
  close_sound();
  say("kein", snd_strerror(r));
}

static float sample(const unsigned char *b) {
  uint32_t v;
  switch (format) {
    case SND_PCM_FORMAT_S16_LE: v = (uint32_t)b[0] << 16 | (uint32_t)b[1] << 24; break;
    case SND_PCM_FORMAT_S24_LE:
    case SND_PCM_FORMAT_S24_3LE: v = (uint32_t)b[0] << 8 | (uint32_t)b[1] << 16 | (uint32_t)b[2] << 24; break;
    default: v = (uint32_t)b[0] | (uint32_t)b[1] << 8 | (uint32_t)b[2] << 16 | (uint32_t)b[3] << 24;
  }
  return (int32_t)v / 2147483648.f;
}

// Takes everything that has arrived since the last call
static void listen_sound(void) {
  static unsigned char buffer[1024 * 64 * 4];
  int bytes = format == SND_PCM_FORMAT_S16_LE ? 2 : format == SND_PCM_FORMAT_S24_3LE ? 3 : 4;
  for (int round = 0; round < 64; round++) {
    snd_pcm_sframes_t n = snd_pcm_readi(pcm, buffer, 1024);
    if (n == -EAGAIN || n == 0) return;
    if (n == -EPIPE) { // we were too slow, go on with fresh sound
      if (snd_pcm_prepare(pcm) < 0 || snd_pcm_start(pcm) < 0) { close_sound(); return; }
      continue;
    }
    if (n < 0) { close_sound(); return; } // unplugged or switched to another mode: open_sound looks again
    for (snd_pcm_sframes_t i = 0; i < n; i++) for (int k = 0; k < INPUTS; k++) ring[k][(pos + i) % RING] = sample(buffer + (i * inputs + k) * bytes);
    pos += n;
  }
}

// About 30 times per second
static void tick(void) {
  static int count;
  count++;
  if (!wanted) { close_sound(); message[0] = reason[0] = 0; return; }
  if (!pcm) { if (count % 30 == 1 || !message[0]) open_sound(); return; }
  listen_sound();
  if (!pcm) return;
  if (pos == last) { if (++still > 60) { close_sound(); say("kein", "no more sound data from the L-8."); } return; }
  still = 0;
  last = pos;
  if (pos < 16384) return;
  int empty = 1;
  for (int k = 0; k < INPUTS && empty; k++) for (int i = 1; i <= 2048; i++) if (ring[k][(pos - i) % RING] != 0) { empty = 0; break; }
  if (empty) say("stumm", ""); else message[0] = reason[0] = 0;
  double db[NB];
  // Order according to the manual: master L, R, 1 to 6, 7 L, 7 R, 8 L, 8 R
  for (int k = 0; k < 8; k++) if (wanted >> k & 1) {
    if (k < 6) spectrum(2 + k, -1, pos, rate, db); else spectrum(8 + 2 * (k - 6), 9 + 2 * (k - 6), pos, rate, db);
    print_levels(k, rate, db);
  }
}

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }

// Self-test without a sound card: --test <Hz> <dB>
static int self_test(double f, double level) {
  double a = pow(10, level / 20), db[NB];
  for (int i = 0; i < RING; i++) ring[0][i] = a * sin(2 * PI * f * i / 48000);
  spectrum(0, -1, RING, 48000, db);
  print_levels(0, 48000, db);
  return 0;
}

int main(int c, char **v) {
  setvbuf(stdout, NULL, _IOLBF, 0);
  prepare();
  if (c > 3 && !strcmp(v[1], "--test")) return self_test(atof(v[2]), atof(v[3]));
  char line[256];
  size_t have = 0;
  for (double next = now();;) {
    double t = now();
    if (t >= next) { tick(); next += 1 / 30.; if (next < now()) next = now(); continue; }
    struct pollfd p = {0, POLLIN, 0};
    if (poll(&p, 1, (int)ceil((next - t) * 1000)) <= 0) continue;
    ssize_t n = read(0, line + have, sizeof line - 1 - have);
    if (n < 0 && errno == EINTR) continue;
    if (n <= 0) break;
    have += n;
    line[have] = 0;
    for (char *end; (end = strchr(line, '\n'));) {
      *end = 0;
      if (line[0] == 'k') { wanted = 0; for (char *q = line + 1; *q; q++) if (*q >= '0' && *q <= '7') wanted |= 1u << (*q - '0'); }
      have -= end + 1 - line;
      memmove(line, end + 1, have + 1);
    }
    if (have >= sizeof line - 1) have = 0;
  }
  close_sound();
  return 0;
}
