//! Cold-path market-state logger. Drop into src/metrics/ and spawn from the orchestrator (tokio).
//! Writes 1 Hz rows read from lock-free atomics; never touches the hot path.
//! Untested sketch: requires the `chrono` and `tokio` crates.
use std::{fs::OpenOptions, io::Write, time::Duration};
use tokio::time::interval;

pub struct StateSnapshot { pub mid: f64, pub vol: f64, pub obi_z: f64, pub spread: f64, pub binance_diff_bps: f64 }

pub async fn run<F>(path: String, read: F) where F: Fn() -> StateSnapshot + Send + 'static {
    let new = !std::path::Path::new(&path).exists();
    let mut f = OpenOptions::new().create(true).append(true).open(&path).expect("open market_state");
    if new { writeln!(f, "timestamp,mid,vol,obi_z,spread,binance_diff_bps").ok(); }
    let mut tick = interval(Duration::from_secs(1));
    let mut n = 0u32;
    loop {
        tick.tick().await;
        let s = read();
        let ts = chrono::Utc::now().format("%Y-%m-%dT%H:%M:%S%.3fZ");
        writeln!(f, "{ts},{},{},{},{},{}", s.mid, s.vol, s.obi_z, s.spread, s.binance_diff_bps).ok();
        n += 1;
        if n % 10 == 0 { f.flush().ok(); }
    }
}
