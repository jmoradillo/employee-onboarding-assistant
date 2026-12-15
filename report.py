"""CSV e informe del benchmark en output/ (dueño: B en equipo de 3)."""

import csv
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

from config import MODELS, OUTPUT_DIR, TEMPERATURE


def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def guardar_csv(filas: list[dict]) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / f"benchmark_{_stamp()}.csv"
    if not filas:
        path.write_text("", encoding="utf-8")
        return path
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        writer.writeheader()
        writer.writerows(filas)
    return path


def generar_reporte_md(filas: list[dict], csv_path: Path) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / f"report_{_stamp()}.md"
    lineas = [
        "# Informe de benchmark — Employee Onboarding Assistant",
        "",
        f"- Generado: {datetime.now(timezone.utc).isoformat()}",
        f"- Temperatura: {TEMPERATURE}",
        f"- Modelos: {', '.join(MODELS)}",
        f"- CSV: `{csv_path.name}`",
        "",
        "| Modelo | Runs OK | ms media | output tokens media | total tokens media |",
        "|--------|---------|----------|---------------------|--------------------|",
    ]
    for modelo in MODELS:
        ok = [f for f in filas if f["modelo"] == modelo and f["elapsed_ms"] is not None]
        ms = mean(f["elapsed_ms"] for f in ok) if ok else 0
        out = mean(f["output_tokens"] for f in ok) if ok else 0
        tot = mean(f["total_tokens"] for f in ok) if ok else 0
        lineas.append(f"| {modelo} | {len(ok)} | {ms:.0f} | {out:.1f} | {tot:.1f} |")

    lineas.extend(["", "## Errores", ""])
    errores = [f for f in filas if f["error"]]
    if errores:
        for e in errores:
            lineas.append(f"- `{e['caso_id']}` × `{e['modelo']}`: {e['error']}")
    else:
        lineas.append("Ninguno.")

    path.write_text("\n".join(lineas), encoding="utf-8")
    return path