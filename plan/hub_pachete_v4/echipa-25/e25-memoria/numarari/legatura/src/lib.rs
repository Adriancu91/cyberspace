//! Legătura C peste `numarari`, doar pentru probele din Python (ctypes). Scrisă de noi.
//! Tabelul NU se copiază: Python ține octeții fișierului, aici se ține doar privirea peste ei.
use numarari::Tabel;

/// Deschide (cu verificarea structurii și a SHA-256). Întoarce un mâner sau nul.
/// # Safety
/// `p` trebuie să arate spre `n` octeți care trăiesc cât mânerul.
#[no_mangle]
pub unsafe extern "C" fn nm_deschide(p: *const u8, n: usize) -> *mut core::ffi::c_void {
    let d: &'static [u8] = core::slice::from_raw_parts(p, n);
    match Tabel::deschide_verificat(d) {
        Ok(t) => Box::into_raw(Box::new(t)) as *mut _,
        Err(_) => core::ptr::null_mut(),
    }
}

/// # Safety
/// `h` vine din `nm_deschide`.
#[no_mangle]
pub unsafe extern "C" fn nm_inchide(h: *mut core::ffi::c_void) {
    if !h.is_null() {
        drop(Box::from_raw(h as *mut Tabel<'static>));
    }
}

/// Distribuția întreagă (V numere f64) pentru contextul dat.
/// # Safety
/// `ctx` are `nc` simboluri, `out` are loc de V numere.
#[no_mangle]
pub unsafe extern "C" fn nm_distributie(h: *const core::ffi::c_void, ctx: *const u16, nc: usize, alfa: f64, out: *mut f64) {
    let t = &*(h as *const Tabel<'static>);
    let c = core::slice::from_raw_parts(ctx, nc);
    let o = core::slice::from_raw_parts_mut(out, t.v());
    t.distributie(c, alfa, o);
}

/// p(y | ctx).
/// # Safety
/// `ctx` are `nc` simboluri.
#[no_mangle]
pub unsafe extern "C" fn nm_prob(h: *const core::ffi::c_void, ctx: *const u16, nc: usize, y: u16, alfa: f64) -> f64 {
    let t = &*(h as *const Tabel<'static>);
    t.prob(core::slice::from_raw_parts(ctx, nc), y, alfa)
}

// --- v2 (SIM-G, 24 dec): același lucru peste `Tabel2` (formatul tăiat). ---
use numarari::Tabel2;

/// Deschide un tabel v2 (cu verificarea structurii și a SHA-256). Întoarce un mâner sau nul.
/// # Safety
/// `p` trebuie să arate spre `n` octeți care trăiesc cât mânerul.
#[no_mangle]
pub unsafe extern "C" fn nm2_deschide(p: *const u8, n: usize) -> *mut core::ffi::c_void {
    let d: &'static [u8] = core::slice::from_raw_parts(p, n);
    match Tabel2::deschide_verificat(d) {
        Ok(t) => Box::into_raw(Box::new(t)) as *mut _,
        Err(_) => core::ptr::null_mut(),
    }
}

/// # Safety
/// `h` vine din `nm2_deschide`.
#[no_mangle]
pub unsafe extern "C" fn nm2_inchide(h: *mut core::ffi::c_void) {
    if !h.is_null() {
        drop(Box::from_raw(h as *mut Tabel2<'static>));
    }
}

/// Distribuția întreagă (V numere f64) pentru contextul dat, din tabelul v2.
/// # Safety
/// `ctx` are `nc` simboluri, `out` are loc de V numere.
#[no_mangle]
pub unsafe extern "C" fn nm2_distributie(h: *const core::ffi::c_void, ctx: *const u16, nc: usize, alfa: f64, out: *mut f64) {
    let t = &*(h as *const Tabel2<'static>);
    let c = core::slice::from_raw_parts(ctx, nc);
    let o = core::slice::from_raw_parts_mut(out, t.v());
    t.distributie(c, alfa, o);
}

/// SIM-G2: urmarea unică a contextului de `k` simboluri (ultimele din `ctx`) în tabelul v2, sau −1.
/// # Safety
/// `h` vine din `nm2_deschide`; `ctx` are `nc` simboluri.
#[no_mangle]
pub unsafe extern "C" fn nm2_urmare_unica(h: *const core::ffi::c_void, ctx: *const u16, nc: usize, k: usize) -> i32 {
    let t = &*(h as *const Tabel2<'static>);
    match t.urmare_unica(core::slice::from_raw_parts(ctx, nc), k) {
        Some(y) => y as i32,
        None => -1,
    }
}
