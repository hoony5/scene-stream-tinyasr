// SPDX-License-Identifier: GPL-3.0-or-later
use std::io::{self, Read};
use tinyasr::{Models, Transcription};
fn run() -> Result<(), String> {
    let args: Vec<_> = std::env::args_os().collect();
    if args.len() != 3 {
        return Err("usage: worker ASR VAD < PCM16LE".into());
    }
    let mut pcm = Vec::new();
    io::stdin()
        .take(320001)
        .read_to_end(&mut pcm)
        .map_err(|e| e.to_string())?;
    if pcm.is_empty() || pcm.len() > 320000 || pcm.len() % 2 != 0 {
        return Err("expected 16kHz mono PCM16LE <=10s".into());
    }
    let samples: Vec<f32> = pcm
        .chunks_exact(2)
        .map(|b| i16::from_le_bytes([b[0], b[1]]) as f32 / 32768.0)
        .collect();
    let mut m = Models::load_file(&args[1], &args[2]).map_err(|e| e.to_string())?;
    m.set_threads(2);
    if !m.langs().contains(&"ko") {
        return Err("Korean model required".into());
    }
    let mut tr = Transcription::new(&m, "ko", 4)?;
    let mut words = Vec::new();
    for chunk in samples.chunks(3200) {
        tr.push(chunk);
        for ws in tr.by_ref() {
            words.extend(ws);
        }
    }
    tr.finish();
    for ws in tr {
        words.extend(ws);
    }
    let mut s = String::new();
    for w in words {
        if !s.is_empty() && !w.join {
            s.push(' ');
        }
        s.push_str(&w.text);
        if s.len() > 4096 {
            return Err("transcript exceeds limit".into());
        }
    }
    if s.trim().is_empty() {
        return Err("no speech".into());
    }
    println!("{s}");
    Ok(())
}
fn main() {
    if let Err(e) = run() {
        eprintln!("{e}");
        std::process::exit(1);
    }
}
