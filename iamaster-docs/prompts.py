#!/usr/bin/env python3
"""Genera 2-pack-prompts.html. Los [corchetes] son lo que la persona cambia."""
import html, re

SECCIONES = [
 ("La fórmula", "para pedir bien a cualquier IA", [
  ("Fórmula R·T·C·F", "Actúa como [ROL: experto en ventas, diseñador, contador…]. Tu tarea es [TAREA: escribir, crear, analizar…]. Contexto: [quién eres, qué vendes, a quién le hablas, en qué ciudad]. Formato: [cómo lo quieres: lista de 5 puntos, máximo 80 palabras, tabla, tono cercano]."),
  ("Que la IA te pregunte primero", "Quiero [tu objetivo]. Antes de responder, hazme 5 preguntas sobre mi negocio para darte la mejor respuesta posible."),
  ("Mejorar una respuesta", "Hazlo más corto, más cercano y con palabras que usamos en Perú. Quita frases genéricas como “en el dinámico mundo”, “sin lugar a dudas” o “potencia”."),
  ("Que escriba con tu estilo", "Te voy a pegar 3 textos que yo escribí. Analiza mi tono, mis palabras y el largo de mis frases, y descríbeme mi estilo en 5 puntos. Desde ahora escribe siempre así: [pega tus 3 textos]"),
 ]),
 ("Negocio y ventas", "", [
  ("Calcular tu precio", "Vendo [producto]. Mis costos son: insumos [S/ ], empaque [S/ ], delivery [S/ ] y me toma [horas] hacerlo. Calcula mi costo real contando mi tiempo y sugiéreme un precio con [30 %] de ganancia. Explícamelo paso a paso."),
  ("Nombre y eslogan", "Voy a abrir un negocio de [qué vendes] en [ciudad] para [público]. Dame 10 nombres cortos, fáciles de decir y en español, cada uno con un eslogan. Quiero sonar [divertido / elegante / cercano]."),
  ("Descripción que vende", "Escribe una descripción para vender [producto] en Marketplace, Instagram y WhatsApp. Incluye 3 beneficios, 1 dato que dé confianza y una pregunta al final. Máximo 60 palabras."),
  ("Responder una mala reseña", "Un cliente dejó esta reseña: [pega la reseña]. Escribe una respuesta amable, que no suene a excusa, que ofrezca una solución y que invite a volver. Máximo 60 palabras."),
  ("Cotización profesional", "Actúa como asesor comercial. Arma una cotización para [cliente] por [productos o servicios y cantidades]. Incluye detalle, plazo de entrega, forma de pago, validez de la oferta y un cierre amable. En formato listo para enviar por WhatsApp."),
  ("Promoción de temporada", "Dame 10 ideas de promociones de [fecha: Navidad, Día de la Madre, fin de mes] para [tu negocio] que no bajen mucho mi ganancia. Ordénalas de la más fácil a la más difícil."),
 ]),
 ("Redes sociales", "posts, carruseles y reels", [
  ("Calendario del mes", "Tengo un negocio de [rubro] en [ciudad]. Dame 30 ideas de publicaciones para este mes, una por día. Mezcla: 40 % posts que enseñan, 30 % que conectan (mi historia, mi equipo) y 30 % que venden. Ponlo en una tabla con día, tema y tipo (post, carrusel o reel)."),
  ("3 captions listos", "Escribe 3 captions para Instagram sobre [tema o producto]. Tono [divertido / cercano], 2 emojis, una pregunta al final para que comenten y 5 hashtags relevantes en español."),
  ("Carrusel de 5 slides", "Crea el texto de un carrusel de 5 slides sobre [tema]. Slide 1: un gancho que dé curiosidad. Slides 2 a 4: un consejo por slide, máximo 20 palabras cada uno. Slide 5: llamada a la acción para comentar [PALABRA]."),
  ("Guion de reel de 30 segundos", "Escribe el guion de un reel de 30 segundos sobre [tema]. Estructura: gancho en los primeros 2 segundos, 3 tips rápidos y llamada a la acción. Escríbelo como lo diría una persona, frases cortas, y sugiere qué imagen va en cada parte."),
  ("Ganchos que detienen el scroll", "Dame 15 ganchos para el inicio de un video sobre [tema]. Usa estas palancas: curiosidad, error común, pregunta que duele, resultado rápido y contradicción."),
  ("Bio de Instagram o TikTok", "Escribe 5 bios de máximo 150 caracteres para mi cuenta de [negocio] en [ciudad]. Debe decir qué hago, para quién y qué tiene que hacer la persona (escribir, comprar, agendar). Con emojis."),
 ]),
 ("WhatsApp Business", "app gratuita, sin RUC", [
  ("Mensaje de bienvenida", "Escribe un mensaje de bienvenida para el WhatsApp de [negocio]. Que salude, diga en una línea qué vendemos y muestre 3 opciones numeradas: 1 ver catálogo, 2 horario y ubicación, 3 hablar con una persona. Máximo 50 palabras, tono amable."),
  ("Mensaje de ausencia", "Escribe un mensaje de ausencia para cuando estamos cerrados. Que diga nuestro horario ([horario]), que responderemos apenas abramos y que deje el link del catálogo: [link]."),
  ("Respuestas rápidas", "Escribe 8 respuestas rápidas de WhatsApp para [negocio] sobre: horario, ubicación, delivery, formas de pago, precios, garantía, tiempos de entrega y cómo hacer un pedido. Cada una con un atajo (ej. /horario) y máximo 40 palabras."),
  ("Descripciones del catálogo", "Escribe descripciones cortas para el catálogo de WhatsApp de estos productos: [lista]. Máximo 25 palabras cada una, con el beneficio principal."),
 ]),
 ("Webs y apps", "para crear en Claude, ChatGPT o Gemini", [
  ("Mini página web de un negocio", "Crea una página web de una sola página, moderna y adaptada al celular, para [nombre del negocio], un/una [rubro] en [ciudad]. Colores: [colores]. Secciones: portada con frase gancho, servicios o productos con precios, por qué elegirnos, testimonios de ejemplo, ubicación y un botón grande de WhatsApp al número [+51 9XX XXX XXX]. Todo en un solo archivo HTML."),
  ("Cambios en la web", "Ahora haz estos cambios: [cambia el color principal a rojo / agrega una galería de 6 fotos / agrega un formulario de contacto]. Mantén todo lo demás igual."),
  ("App de lista de compras", "Crea una app web sencilla de lista de compras en un solo archivo HTML. Que pueda agregar productos con cantidad, marcarlos como comprados, borrarlos y que se guarden aunque cierre el navegador. Diseño bonito para celular."),
  ("App de finanzas personales", "Crea una app web de finanzas personales en un solo archivo HTML. Que registre ingresos y gastos con fecha, monto y categoría; muestre el saldo del mes, un gráfico de gastos por categoría y que guarde los datos en el navegador. Diseño moderno para celular."),
  ("Catálogo con pedido por WhatsApp", "Crea un catálogo web para [negocio] en un solo archivo HTML. Con categorías, fotos de ejemplo, precios y un carrito. Al terminar, el botón “Pedir” debe abrir WhatsApp al número [+51 9XX XXX XXX] con el pedido ya escrito."),
  ("Arreglar un error", "Mi código tiene este problema: [describe qué pasa]. Este es el mensaje de error: [pega el error]. Explícame en palabras simples qué está mal y dame el código corregido completo."),
 ]),
 ("Imágenes y diseño", "para Canva, Gemini, Designer o Meta AI", [
  ("Logo", "Diseña un logo minimalista para [nombre], un negocio de [rubro]. Estilo [moderno / artesanal / elegante], colores [colores], fondo blanco, sin textos pequeños."),
  ("Foto de producto", "Foto profesional de [producto] sobre una mesa de [madera / mármol], luz natural de ventana, fondo desenfocado, estilo publicidad, formato vertical."),
  ("Post para redes", "Diseño de post para Instagram de [negocio] anunciando [promoción]. Estilo moderno, colores [colores], mucho espacio libre para poner el texto."),
 ]),
 ("YouTube", "", [
  ("Elegir tu nicho", "Me gusta [tus intereses] y sé de [tus conocimientos]. Dame 10 ideas de canales de YouTube con su público, el tipo de videos y por qué podrían crecer. Ordénalas de la más fácil a la más difícil."),
  ("Títulos que dan clic", "Dame 10 títulos para un video de YouTube sobre [tema]. Que den curiosidad sin mentir, máximo 60 caracteres."),
  ("Guion de video largo", "Escribe el guion de un video de YouTube de [8] minutos sobre [tema]. Incluye: gancho de 15 segundos, introducción, 3 partes con ejemplos, y cierre con llamada a suscribirse. Marca dónde va cada imagen o clip."),
  ("Idea de miniatura", "Dame 5 ideas de miniatura para un video sobre [tema]: qué imagen, qué expresión, qué texto de máximo 4 palabras y qué colores."),
 ]),
 ("Productividad y aprendizaje", "", [
  ("Correo profesional", "Escribe un correo [formal / cercano] para [destinatario]. Quiero [pedir / avisar / reclamar] esto: [detalle]. Máximo 100 palabras, con asunto."),
  ("Resumir un PDF o un audio", "Resume este texto en 5 puntos clave y dame una lista de tareas con responsable y fecha: [pega el texto o la transcripción]."),
  ("Excel con fórmulas", "Dame la fórmula de Excel para [lo que quieres calcular]. Mis datos están así: [columnas]. Explícame dónde pegarla, paso a paso."),
  ("Planifica tu semana", "Estas son mis tareas de la semana: [lista]. Organízalas por día según su importancia y urgencia, con máximo 3 prioridades por día."),
  ("La IA como profesor", "Explícame [tema] como si tuviera 12 años, con un ejemplo de [tu negocio o tu vida]. Luego hazme 5 preguntas para practicar y corrígeme."),
  ("Menú semanal", "Arma un menú de almuerzos peruanos para [4] personas, de lunes a viernes, económico y sin repetir. Luego la lista de compras ordenada por mercado y bodega."),
 ]),
]


def fmt(t):
    t = html.escape(t)
    return re.sub(r'\[([^\]]+)\]', r'<u>[\1]</u>', t)


partes = []
n = 0
for i, (tit, sub, ps) in enumerate(SECCIONES):
    cls = 'sec no'
    partes.append(f'<div class="{cls}"><h2><span class="num">{i + 1}</span>{html.escape(tit)}{" <span>" + html.escape(sub) + "</span>" if sub else ""}</h2>')
    for t, p in ps:
        n += 1
        partes.append(f'<div class="prompt"><div class="t">{n:02d} · {html.escape(t)}</div>{fmt(p)}</div>')
    partes.append('</div>')

pagina = f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><link rel="stylesheet" href="estilo.css"><title>Pack de prompts IA Master</title></head><body>
<div class="portada"><div class="logo"><div class="mk">IA</div>MASTER</div>
<h1>Pack de prompts<br>gratis</h1><div class="it">{n} prompts listos para copiar y pegar.</div>
<p>Funcionan en Claude, ChatGPT, Gemini o Copilot. Cambia lo que está entre <span style="color:#FFD34D">[corchetes]</span> por los datos de tu negocio. Si una IA se queda sin uso gratis, pega el mismo prompt en otra.</p>
<div class="pie">Regalo de la Comunidad IA Master Libre · Comparte este PDF con quien lo necesite.</div></div>
<div class="caja tip" style="margin-top:0"><b>Cómo usar este pack:</b> 1) copia el prompt, 2) cambia lo que está entre [corchetes], 3) pégalo en tu IA favorita, 4) si no te gusta la respuesta, pídele cambios: “más corto”, “más peruano”, “con emojis”. ¡La IA mejora mientras más conversas con ella!</div>
{''.join(partes)}
<div class="caja ok" style="margin-top:8mm"><b>¿Quieres ir más allá?</b> Publicar tu web con dominio, crear tu app con pagos, automatizar tus redes o tener tu sistema de contenido funcionando: hazlo con el curso grabado a tu ritmo o conmigo en 1 día. Más información en el link de @iamaster.oficial.</div>
</body></html>'''
open(__file__.replace('prompts.py', '2-pack-prompts.html'), 'w', encoding='utf-8').write(pagina)
print(n, 'prompts')
