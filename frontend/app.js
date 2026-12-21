const formulario = document.querySelector('#liquidacion')
const guardados = document.querySelector('#guardados')
const planIsapre = formulario.elements.plan_isapre_uf
const hoja = document.querySelector('.hoja')
const resultado = document.querySelector('#resultado')
const mensaje = document.querySelector('#mensaje')
const botones = document.querySelectorAll('button[form="liquidacion"]')
const clp = new Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP' })
const mes = new Intl.DateTimeFormat('es-CL', { month: 'long', year: 'numeric' })

// Caso ficticio para probar la aplicación sin escribir cada campo.
const EJEMPLO = {
  empresa_nombre: 'Comercial Los Perales SpA',
  empresa_rut: '76.543.210-3',
  trabajador_nombre: 'John Doe',
  trabajador_rut: '15.678.234-5',
  cargo: 'Analista contable',
  fecha_ingreso: '2023-04-03',
  contrato: 'INDEFINIDO',
  sueldo_base: 1150000,
  dias_trabajados: 30,
  jornada_semanal: 42,
  horas_extra: 6,
  otros_imponibles: 0,
  colacion: 55000,
  movilizacion: 45000,
  asignacion_familiar: 0,
  afp: 'MODELO',
  salud: 'FONASA',
  otros_descuentos: 0,
}

let trabajadores = []

async function solicitar(url, opciones) {
  const respuesta = await fetch(url, opciones)
  if (!respuesta.ok) {
    const error = await respuesta.json().catch(() => null)
    const detalles = error?.extra?.map?.(({ key, message }) => (key ? `${key}: ${message}` : message))
    throw new Error(detalles?.join('. ') || error?.detail || 'No fue posible conectar con el servidor')
  }
  return respuesta
}

const enviar = (url, datos) =>
  solicitar(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(datos),
  })

function descargar(blob, nombre) {
  const url = URL.createObjectURL(blob)
  Object.assign(document.createElement('a'), { href: url, download: nombre }).click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

function actualizarHoja() {
  const { empresa_nombre, trabajador_nombre, periodo } = formulario.elements
  const [anio, numero] = periodo.value.split('-').map(Number)
  document.querySelector('#hoja-empresa').textContent = empresa_nombre.value.trim() || 'Tu empresa'
  document.querySelector('#hoja-trabajador').textContent = trabajador_nombre.value.trim() || 'Nombre del trabajador'
  document.querySelector('#hoja-mes').textContent = numero ? mes.format(new Date(anio, numero - 1)) : ''
}

function mostrarIsapre() {
  const esIsapre = formulario.elements.salud.value === 'ISAPRE'
  planIsapre.closest('label').hidden = !esIsapre
  planIsapre.disabled = !esIsapre
}

function rellenar(valores) {
  for (const [campo, valor] of Object.entries(valores)) {
    if (formulario.elements[campo]) formulario.elements[campo].value = valor
  }
  mostrarIsapre()
  actualizarHoja()
  hoja.classList.add('desactualizada')
}

async function cargarTrabajadores() {
  const [empresas, lista] = await Promise.all(
    ['/empresas', '/trabajadores'].map(async (url) => (await solicitar(url)).json()),
  )
  const nombres = new Map(empresas.map(({ rut, nombre }) => [rut, nombre]))
  trabajadores = lista
  guardados.replaceChildren(
    new Option('Seleccionar…', ''),
    ...lista.map((t, i) => new Option(`${t.nombre} · ${nombres.get(t.empresa_rut)}`, i)),
  )
  guardados.closest('label').hidden = lista.length === 0
}

function llenar(lista, items, total) {
  const filas = [...items.filter(([, monto]) => monto), ['Total', total]]
  lista.replaceChildren(
    ...filas.flatMap(([nombre, monto]) => [
      Object.assign(document.createElement('dt'), { textContent: nombre }),
      Object.assign(document.createElement('dd'), { textContent: clp.format(monto) }),
    ]),
  )
}

function mostrarResumen(liquidacion) {
  document.querySelector('#liquido').value = clp.format(liquidacion.liquido)
  llenar(
    document.querySelector('#haberes'),
    [...liquidacion.haberes_imponibles, ...liquidacion.haberes_no_imponibles],
    liquidacion.total_haberes,
  )
  llenar(
    document.querySelector('#descuentos'),
    [...liquidacion.descuentos_legales, ...liquidacion.otros_descuentos],
    liquidacion.total_descuentos,
  )
  document.querySelector('#vacio').hidden = true
  resultado.hidden = false
  hoja.classList.remove('desactualizada')
}

guardados.addEventListener('change', () => {
  const trabajador = trabajadores[guardados.value]
  if (!trabajador) return
  const { rut, nombre, ...campos } = trabajador
  rellenar({ ...campos, trabajador_rut: rut, trabajador_nombre: nombre })
  if (trabajador.salud !== 'ISAPRE') planIsapre.value = ''
  guardados.value = ''
})

document.querySelector('#ejemplo').addEventListener('click', () => {
  rellenar(EJEMPLO)
  formulario.elements.gratificacion_legal.checked = true
  formulario.requestSubmit(botones[0])
})

formulario.elements.salud.addEventListener('change', mostrarIsapre)
formulario.addEventListener('input', () => {
  hoja.classList.add('desactualizada')
  actualizarHoja()
})

formulario.addEventListener('submit', async (evento) => {
  evento.preventDefault()
  const datos = {
    ...Object.fromEntries(new FormData(formulario)),
    gratificacion_legal: formulario.elements.gratificacion_legal.checked,
  }

  mensaje.textContent = ''
  botones.forEach((boton) => (boton.disabled = true))
  try {
    mostrarResumen(await (await enviar('/liquidaciones/calcular', datos)).json())
    if (evento.submitter?.value === 'pdf') {
      descargar(await (await enviar('/liquidaciones/pdf', datos)).blob(), `liquidacion-${datos.periodo}.pdf`)
      await cargarTrabajadores()
    }
  } catch (error) {
    mensaje.textContent = error.message
  } finally {
    botones.forEach((boton) => (boton.disabled = false))
  }
})

const hoy = new Date()
formulario.elements.periodo.value = `${hoy.getFullYear()}-${String(hoy.getMonth() + 1).padStart(2, '0')}`
actualizarHoja()
cargarTrabajadores().catch((error) => (mensaje.textContent = error.message))
