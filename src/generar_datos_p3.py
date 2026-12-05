"""
generar_datos_p3.py
Genero los datos del tercer parcial que mi tienda todavía no exporta:
  1) Comentarios de clientes (Instagram, WhatsApp, Mercado Libre) -> datos de texto
  2) Serie diaria de unidades vendidas -> serie de tiempo para AR/ARIMA
Si existen ventas reales en data/ventas_transacciones.csv uso esas para la serie.
Autor: Emmanuel Mendoza Guzmán (23310035)
"""
import os, sys, random
import numpy as np
import pandas as pd

SEED = 23310035 % 10_000          # uso mi registro como semilla para que todo sea reproducible
rng = np.random.default_rng(SEED)
random.seed(SEED)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "datalake", "raw")

ARTISTAS = ["Stray Kids", "BTS", "SEVENTEEN", "aespa", "TWICE", "ENHYPEN", "ATEEZ", "IVE",
            "BLACKPINK", "LE SSERAFIM", "KATSEYE", "ILLIT", "NewJeans", "TXT", "ROSÉ", "JENNIE"]
PRODUCTOS = ["álbum", "lightstick", "photocard", "hoodie", "playera", "llavero", "póster", "pin",
             "versión digipack", "set de photocards", "bolsa tote"]
CIUDADES = ["Zapopan", "Guadalajara", "Tlaquepaque", "Tonalá", "CDMX", "Monterrey", "León", "Querétaro"]
CANALES = ["Instagram", "WhatsApp", "Mercado Libre", "Tienda física"]

# Cada categoría de comentario tiene plantillas propias. Con esto el texto tiene
# vocabulario distinto por tema, que es lo que después debe descubrir NMF.
PLANTILLAS = {
    "Envío y entrega": [
        "mi paquete con el {p} de {a} lleva {d} días y la guía de paquetería no se actualiza",
        "el envío a {c} tardó muchísimo, la paquetería dijo que estaba en tránsito toda la semana",
        "pedí el {p} por {ch} y todavía no llega, ¿me pasan el número de guía por favor?",
        "la entrega fue rápida, llegó a {c} en {d} días, buen empaque",
        "el repartidor dejó el paquete en otra dirección, ya van {d} días y no me dan solución del envío",
        "¿hacen envíos a {c}? quiero saber el costo de envío y cuánto tarda la paquetería",
        "me llegó el paquete abierto, la caja de envío venía golpeada y sin sello",
        "rastreo la guía y dice entregado pero no recibí nada en {c}",
    ],
    "Producto dañado": [
        "el {p} de {a} llegó roto, la caja venía aplastada y la esquina doblada",
        "mi lightstick de {a} no prende, ya le cambié las pilas y sigue sin funcionar",
        "la photocard venía doblada y rayada, quiero cambio por una en buen estado",
        "el álbum de {a} venía sin photocard y sin póster, le faltan piezas al {p}",
        "el {p} llegó defectuoso, la costura de la hoodie se descosió en la primera lavada",
        "la portada del álbum de {a} venía rayada, ¿aceptan devolución o cambio?",
        "el lightstick de {a} no se conecta por bluetooth a la app, parece defecto de fábrica",
        "la impresión del póster salió borrosa y el {p} tenía una mancha",
    ],
    "Preventa y disponibilidad": [
        "¿ya tienen la preventa del nuevo álbum de {a}? quiero apartar dos versiones",
        "¿cuándo les vuelve a llegar el lightstick de {a}? está agotado en todas partes",
        "quiero apartar el {p} de {a} para el comeback, ¿cuánto es el anticipo de la preventa?",
        "¿van a tener mercancía de {a} para el concierto en México? quiero el {p}",
        "se les agotó el {p} de {a} súper rápido, ¿habrá resurtido pronto?",
        "¿tienen en existencia el álbum de {a} versión digipack o solo por pedido?",
        "¿la preventa del {p} incluye el regalo de preventa y photocard exclusiva?",
        "estoy esperando que llegue el comeback de {a}, avísenme cuando abran preventa",
    ],
    "Atención al cliente": [
        "les mandé mensaje por {ch} hace {d} días y nadie me contesta",
        "la chica de la tienda en Zapopan me atendió súper bien, muy amable y paciente",
        "no responden los mensajes de {ch}, pésimo servicio de atención",
        "pedí factura hace {d} días y no me la han enviado, ¿a quién le pregunto?",
        "me resolvieron el problema rápido por {ch}, excelente atención al cliente",
        "el horario de la tienda en google dice abierto pero estaba cerrado, mala información",
        "quisiera hablar con alguien de atención, me cobraron dos veces el pedido",
        "gracias por contestar tan rápido por {ch}, me ayudaron a escoger el {p}",
    ],
    "Precio y promociones": [
        "el {p} de {a} está muy caro comparado con otras tiendas, ¿tienen descuento?",
        "¿van a tener promoción de buen fin? quiero el {p} con descuento",
        "aceptan meses sin intereses con tarjeta de crédito para el lightstick de {a}?",
        "el precio subió mucho por el tipo de cambio, el álbum de {a} costaba menos",
        "¿hay descuento si compro tres álbumes? me interesa el paquete de {a}",
        "en hot sale vi el {p} a mejor precio, ¿todavía aplica la promoción?",
        "¿cuánto cuesta el {p} de {a}? ¿el precio incluye envío?",
        "la promoción del dos por uno en photocards estuvo increíble, buen precio",
    ],
    "Elogio y experiencia": [
        "me encantó mi {p} de {a}, todo original y en perfecto estado, gracias",
        "la mejor tienda de kpop en {c}, siempre traen todo original",
        "amé el detalle de regalo que venía con mi pedido de {a}, súper lindas",
        "ya es mi tercera compra y todo excelente, recomiendo mucho la tienda",
        "fui al stand en el concierto de {a} y estuvo increíble, muy bonita la mercancía",
        "me salió mi bias en la photocard del álbum de {a}, estoy feliz",
        "todo llegó bien empacado y original, volveré a comprar el {p}",
        "excelente tienda, ambiente bonito y la música de {a} sonando todo el día",
    ],
}
PESOS = {"Envío y entrega": .2, "Producto dañado": .14, "Preventa y disponibilidad": .2,
         "Atención al cliente": .14, "Precio y promociones": .14, "Elogio y experiencia": .18}
SENT = {"Envío y entrega": -1, "Producto dañado": -1, "Preventa y disponibilidad": 0,
        "Atención al cliente": 0, "Precio y promociones": 0, "Elogio y experiencia": 1}
EXTRAS = ["", "", "", " porfa", " gracias!!", " 😭", " 💜", " ayuda", " urge", " saludos", " jaja"]


def generar_comentarios(n=600):
    cats = list(PLANTILLAS)
    fechas = pd.date_range("2025-01-01", "2026-10-31", freq="D")
    filas = []
    for k in range(n):
        cat = rng.choice(cats, p=[PESOS[c] for c in cats])
        # un comentario real suele tener una o dos ideas del mismo tema
        frases = random.sample(PLANTILLAS[cat], 2 if rng.random() < .65 else 1)
        txt = ", ".join(f.format(a=random.choice(ARTISTAS), p=random.choice(PRODUCTOS), c=random.choice(CIUDADES),
                                 d=int(rng.integers(2, 21)), ch=random.choice(CANALES[:3])) for f in frases)
        # algunas personas escriben en mayúsculas o sin acentos, como pasa en redes
        if rng.random() < .15: txt = txt.upper()
        if rng.random() < .2: txt = txt.translate(str.maketrans("áéíóú", "aeiou"))
        txt = txt[0].upper() + txt[1:] + random.choice(EXTRAS)
        filas.append(dict(comentario_id=f"C{k+1:04d}", fecha=random.choice(fechas).date(),
                          canal=random.choice(CANALES), categoria=cat,
                          sentimiento=SENT[cat] if "bien" not in txt and "excelente" not in txt.lower() else 1,
                          texto=txt))
    return pd.DataFrame(filas).sort_values("fecha").reset_index(drop=True)


# Conciertos de estadio/arena en México que uso como choques de demanda (fechas aproximadas)
CONCIERTOS = ["2023-04-26", "2024-02-17", "2025-04-29", "2025-08-15", "2026-05-08", "2026-07-18", "2026-09-26"]
BUEN_FIN = [("2023-11-17", "2023-11-20"), ("2024-11-15", "2024-11-18"),
            ("2025-11-13", "2025-11-17"), ("2026-11-13", "2026-11-17")]
HOT_SALE = [("2023-05-29", "2023-06-06"), ("2024-05-27", "2024-06-04"),
            ("2025-05-26", "2025-06-03"), ("2026-05-25", "2026-06-02")]


def generar_serie():
    """Unidades vendidas por día, enero 2023 a octubre 2026."""
    f = pd.date_range("2023-01-01", "2026-10-31", freq="D")
    t = np.arange(len(f)) / 365.25
    log_l = np.log(24) + np.log(1.11) * t                                   # crecimiento de 11 % anual
    log_l += np.array([-.12, -.15, -.10, -.05, .12, .32, .05])[f.dayofweek]  # lun..dom (sábado alto)
    log_l += np.array([-.05, .05, -.05, .0, .02, .0, .05, .08, .0, .0, .12, .30])[f.month - 1]
    for c in pd.to_datetime(CONCIERTOS):                                    # rampa antes del concierto
        dd = (f - c).days.values
        log_l += np.where((dd > -60) & (dd <= 0), .55 * np.exp(dd / 15), 0)
        log_l += np.where((dd > 0) & (dd < 21), .35 * np.exp(-dd / 6), 0)
    for a, b in BUEN_FIN + HOT_SALE:
        log_l += np.where((f >= a) & (f <= b), .45, 0)
    e = np.zeros(len(f))                                                     # choques de moda AR(1) en log
    for i in range(1, len(f)):
        e[i] = .6 * e[i - 1] + rng.normal(0, .12)
    y = rng.poisson(np.exp(log_l + e))
    return pd.DataFrame({"fecha": f.date, "unidades": y})


def serie_desde_ventas(ruta):
    tx = pd.read_csv(ruta, parse_dates=["fecha"])
    s = tx.groupby("fecha")["cantidad"].sum().asfreq("D", fill_value=0)
    return s.rename("unidades").reset_index().assign(fecha=lambda d: d.fecha.dt.date)


if __name__ == "__main__":
    os.makedirs(os.path.join(RAW, "texto"), exist_ok=True)
    os.makedirs(os.path.join(RAW, "series"), exist_ok=True)
    com = generar_comentarios()
    com.to_csv(os.path.join(RAW, "texto", "comentarios_clientes.csv"), index=False, encoding="utf-8")
    ruta_a2 = os.path.join(BASE, "data", "ventas_transacciones.csv")
    serie = serie_desde_ventas(ruta_a2) if os.path.exists(ruta_a2) else generar_serie()
    serie.to_csv(os.path.join(RAW, "series", "ventas_diarias.csv"), index=False)
    # calendario de eventos conocidos de antemano (variables exógenas para SARIMAX)
    cal = [dict(fecha_inicio=c, fecha_fin=c, tipo="concierto") for c in CONCIERTOS]
    cal += [dict(fecha_inicio=a, fecha_fin=b, tipo="buen_fin") for a, b in BUEN_FIN]
    cal += [dict(fecha_inicio=a, fecha_fin=b, tipo="hot_sale") for a, b in HOT_SALE]
    pd.DataFrame(cal).to_csv(os.path.join(RAW, "series", "calendario_eventos.csv"), index=False)
    print(f"comentarios: {len(com)} | días de serie: {len(serie)} | fuente serie:",
          "ventas reales" if os.path.exists(ruta_a2) else "generador")
