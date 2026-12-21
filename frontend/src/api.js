async function solicitar(url, opciones) {
  const respuesta = await fetch(url, opciones)

  if (!respuesta.ok) {
    const error = await respuesta.json().catch(() => null)
    const detalles = error?.extra?.map?.(({ key, message }) => (key ? `${key}: ${message}` : message))
    throw new Error(detalles?.join('. ') || error?.detail || 'No fue posible conectar con el servidor')
  }

  return respuesta
}

export async function generarPdf(datos) {
  const respuesta = await solicitar('/liquidaciones/pdf', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(datos),
  })
  return respuesta.blob()
}

export async function obtenerTrabajadores() {
  const [empresas, trabajadores] = await Promise.all(
    ['/empresas', '/trabajadores'].map(async (url) => (await solicitar(url)).json()),
  )
  const nombres = Object.fromEntries(empresas.map(({ rut, nombre }) => [rut, nombre]))
  return trabajadores.map((t) => ({ ...t, empresa_nombre: nombres[t.empresa_rut] }))
}
