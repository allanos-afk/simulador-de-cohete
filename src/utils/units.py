"""Conversiones de unidades."""

BAR_TO_PA = 100_000.0
PSI_TO_PA = 6_894.757_293_168_36   # 1 psi = 6894.757... Pa


def bar_to_pa(p_bar: float) -> float:
    return p_bar * BAR_TO_PA


def pa_to_bar(p_pa: float) -> float:
    return p_pa / BAR_TO_PA


def psi_to_pa(p_psi: float) -> float:
    return p_psi * PSI_TO_PA


def pa_to_psi(p_pa: float) -> float:
    return p_pa / PSI_TO_PA


def format_altitude(y_m: float) -> str:
    if abs(y_m) < 1000:
        return f"{y_m:6.1f} m"
    return f"{y_m / 1000:6.2f} km"


def format_velocity(v_ms: float) -> str:
    return f"{v_ms:6.1f} m/s"


def format_time(t_s: float) -> str:
    return f"{t_s:5.2f} s"
