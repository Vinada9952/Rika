use pyo3::prelude::*;
use std::alloc::{alloc_zeroed, dealloc, Layout};
use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{LazyLock, Mutex};

struct Allocation {
    pointer: usize,
    size: usize,
    alignment: usize,
}

static ALLOCATIONS: LazyLock<Mutex<HashMap<u64, Allocation>>> =
    LazyLock::new(|| Mutex::new(HashMap::new()));

static NEXT_ID: AtomicU64 = AtomicU64::new(1);

/// Alloue une zone mémoire initialisée à zéro.
///
/// Retourne (id, taille, alignement).
#[pyfunction]
fn alloc_memory(size: usize) -> PyResult<(u64, usize, usize)> {
    if size == 0 {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "La taille doit être supérieure à zéro",
        ));
    }

    let layout = Layout::from_size_align(size, 8)
        .map_err(|_| {
            pyo3::exceptions::PyValueError::new_err("Layout invalide")
        })?;

    let pointer = unsafe { alloc_zeroed(layout) };

    if pointer.is_null() {
        return Err(pyo3::exceptions::PyMemoryError::new_err(
            "Allocation impossible",
        ));
    }

    let id = NEXT_ID.fetch_add(1, Ordering::Relaxed);

    if id == 0 {
        unsafe {
            dealloc(pointer, layout);
        }

        return Err(pyo3::exceptions::PyRuntimeError::new_err(
            "Identifiants épuisés",
        ));
    }

    let allocation = Allocation {
        pointer: pointer as usize,
        size,
        alignment: layout.align(),
    };

    let mut allocations = ALLOCATIONS.lock()
        .map_err(|_| {
            pyo3::exceptions::PyRuntimeError::new_err(
                "Mutex empoisonné",
            )
        })?;

    allocations.insert(id, allocation);

    Ok((id, size, layout.align()))
}

/// Libère une allocation.
///
/// Les informations retournées par alloc_memory sont
/// nécessaires pour identifier la zone à libérer.
#[pyfunction]
fn drop_memory(id: u64) -> PyResult<(usize, usize)> {
    let allocation = {
        let mut allocations = ALLOCATIONS.lock()
            .map_err(|_| {
                pyo3::exceptions::PyRuntimeError::new_err(
                    "Mutex empoisonné",
                )
            })?;

        allocations.remove(&id)
    };

    let allocation = allocation.ok_or_else(|| {
        pyo3::exceptions::PyValueError::new_err(
            "Allocation inconnue ou déjà libérée",
        )
    })?;

    let layout = Layout::from_size_align(
        allocation.size,
        allocation.alignment,
    ).map_err(|_| {
        pyo3::exceptions::PyRuntimeError::new_err(
            "Layout invalide",
        )
    })?;

    unsafe {
        dealloc(
            allocation.pointer as *mut u8,
            layout,
        );
    }

    Ok((allocation.size, allocation.alignment))
}

#[pymodule]
fn rika_rust(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(alloc_memory, m)?)?;
    m.add_function(wrap_pyfunction!(drop_memory, m)?)?;

    Ok(())
}
