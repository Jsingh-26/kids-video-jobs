"""Put a cover picture in front of a finished upright video as its first frame.

Why: Instagram shows a Reel's first frame as its cover when none is sent.
Nothing of the film is encoded again: one picture (1/24 s) is encoded with the
film's own settings and joined in front; the film's pictures and sound are
copied. The sound starts one silent AAC packet later, so picture (41.67 ms) and
sound (42.67 ms) move together to within 1 ms.

  python3 tools/cover_first_frame.py film.mp4 cover.jpg out.mp4 [ffmpeg]
"""
import os, re, subprocess, sys, tempfile


def run(*a):
    r = subprocess.run(a, capture_output=True)
    if r.returncode:
        raise SystemExit("ffmpeg: " + r.stderr.decode()[-600:])
    return r


def parameter_sets(path, ff):
    """SPS and PPS of a file: must be the same in both, or players may stumble."""
    b = run(ff, "-v", "error", "-i", path, "-c:v", "copy", "-an", "-bsf:v", "h264_mp4toannexb",
            "-frames:v", "1", "-f", "h264", "-").stdout
    n = [x.rstrip(b"\0") for x in re.split(b"\0\0\1", b)]
    return {x for x in n if x and x[0] & 31 in (7, 8)}


def build(film, cover, out, ff="ffmpeg"):
    with tempfile.TemporaryDirectory() as t:
        p = lambda n: os.path.join(t, n)
        # the cover as one frame; the film's own quality number, since the header carries it
        head = open(film, "rb").read()
        m = re.search(rb"x264 - core.{0,900}? crf=([0-9.]+)", head, re.S)
        crf = m.group(1).decode() if m else "18"
        # through raw pictures, so no colour notes get into the header (the films carry none)
        run(ff, "-v", "error", "-y", "-i", cover, "-frames:v", "1", "-vf",
            "scale=1080:1920:flags=lanczos:out_color_matrix=bt601:out_range=tv,format=yuv420p", "-f", "rawvideo", p("c.yuv"))
        run(ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "1080x1920", "-r", "24",
            "-i", p("c.yuv"), "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-profile:v", "high",
            "-level", "4.0", "-video_track_timescale", "12288", p("c.mp4"))
        a, b = parameter_sets(p("c.mp4"), ff), parameter_sets(film, ff)
        if a != b:
            raise SystemExit("picture headers differ: " + str([x.hex() for x in a ^ b]))
        run(ff, "-v", "error", "-y", "-i", film, "-map", "0:v:0", "-c", "copy", p("v.mp4"))
        open(p("l.txt"), "w").write("file '%s'\nfile '%s'\n" % (p("c.mp4"), p("v.mp4")))
        run(ff, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", p("l.txt"), "-c", "copy",
            "-bsf:v", "setts=pts=PTS:dts=N*512-1024:duration=512",  # the regular order the film had (2 pictures ahead)
            "-video_track_timescale", "12288", p("j.mp4"))
        # sound: one silent packet, then every packet of the film
        run(ff, "-v", "error", "-y", "-i", film, "-map", "0:a:0", "-c", "copy", "-f", "adts", p("a.aac"))
        run(ff, "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "1",
            "-c:a", "aac", "-profile:a", "aac_low", "-b:a", "256k", "-f", "adts", p("s.aac"))
        s = open(p("s.aac"), "rb").read()
        ln = lambda i: (s[i + 3] & 3) << 11 | s[i + 4] << 3 | s[i + 5] >> 5
        i = 0
        for _ in range(4):
            i += ln(i)
        film_aac = open(p("a.aac"), "rb").read()
        if film_aac[2:4] != s[i + 2:i + 4] and (film_aac[2], film_aac[3] & 0xC0) != (s[i + 2], s[i + 3] & 0xC0):
            raise SystemExit("sound settings differ")
        open(p("j.aac"), "wb").write(s[i:i + ln(i)] + film_aac)
        run(ff, "-v", "error", "-y", "-i", p("j.mp4"), "-i", p("j.aac"), "-map", "0:v", "-map", "1:a",
            "-c", "copy", "-bsf:a", "aac_adtstoasc", "-movflags", "+faststart", "-map_metadata", "-1", out)


def hashes(path, kind, ff):
    if kind == "v":
        t = run(ff, "-v", "error", "-i", path, "-map", "0:v:0", "-fps_mode", "passthrough", "-f", "framemd5", "-").stdout.decode()
        return [l.split(",")[-1].strip() for l in t.splitlines() if l and l[0] != "#"]
    import array
    return array.array("h", run(ff, "-v", "error", "-i", path, "-map", "0:a:0", "-f", "s16le", "-").stdout)


def check(film, out, ff="ffmpeg"):
    """Every picture after the first the same as the film's; the sound the same, 2048 samples later."""
    v0, v1 = hashes(film, "v", ff), hashes(out, "v", ff)
    a0, a1 = hashes(film, "a", ff), hashes(out, "a", ff)
    off = 2048 * 2
    m = min(len(a0), len(a1) - off)
    worst = max(abs(x - y) for x, y in zip(a0[:m], a1[off:off + m]))
    lead = max(abs(x) for x in a1[:off])
    return {"frames": (len(v0), len(v1)), "pictures_same": v0 == v1[1:], "sound_samples": (len(a0) // 2, len(a1) // 2),
            "sound_compared": m // 2, "sound_worst_difference": worst, "loudest_before_start": lead}


if __name__ == "__main__":
    f = sys.argv[4] if len(sys.argv) > 4 else "ffmpeg"
    build(sys.argv[1], sys.argv[2], sys.argv[3], f)
    print(check(sys.argv[1], sys.argv[3], f))
