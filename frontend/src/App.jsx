import { useEffect, useRef, useState } from 'react'
import { generarPdf, obtenerTrabajadores } from './api.js'

const AFPS = ['CAPITAL', 'CUPRUM', 'HABITAT', 'MODELO', 'PLANVITAL', 'PROVIDA', 'UNO']

function Campo({ etiqueta, ...props }) {
  return (
    <label>
      {etiqueta}
      <input required {...props} />
    </label>
  )
}

function Numero(props) {
  return <Campo type="number" min="0" defaultValue="0" {...props} />
}

function CampoRut(props) {
  return (
    <Campo
      maxLength="12"
      pattern="\d{1,2}\.?\d{3}\.?\d{3}-?[\dkK]"
      placeholder="12.345.678-9"
      title="Formato 12.345.678-9"
      {...props}
    />
  )
}

function descargar(blob, nombre) {
  const url = URL.createObjectURL(blob)
  const enlace = document.createElement('a')
  enlace.href = url
  enlace.download = nombre
  enlace.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export default function App() {
  const formularioRef = useRef(null)
  const [trabajadores, setTrabajadores] = useState([])
  const [salud, setSalud] = useState('FONASA')
  const [planIsapre, setPlanIsapre] = useState('')
  const [generando, setGenerando] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    obtenerTrabajadores().then(setTrabajadores, (e) => setError(e.message))
  }, [])

  function cargarTrabajador(evento) {
    const trabajador = trabajadores[evento.target.value]
    if (!trabajador) return

    const { rut, nombre, salud, plan_isapre_uf, ...campos } = trabajador
    const valores = { ...campos, trabajador_rut: rut, trabajador_nombre: nombre }
    for (const [campo, valor] of Object.entries(valores)) {
      formularioRef.current.elements[campo].value = valor
    }
    setSalud(salud)
    setPlanIsapre(salud === 'ISAPRE' ? plan_isapre_uf : '')
  }

  async function enviar(evento) {
    evento.preventDefault()
    const formulario = new FormData(evento.currentTarget)
    const datos = {
      ...Object.fromEntries(formulario),
      gratificacion_legal: formulario.has('gratificacion_legal'),
    }

    setError('')
    setGenerando(true)
    try {
      descargar(await generarPdf(datos), `liquidacion-${datos.periodo}.pdf`)
      setTrabajadores(await obtenerTrabajadores())
    } catch (e) {
      setError(e.message)
    } finally {
      setGenerando(false)
    }
  }

  return (
    <main>
      <h1>Liquidación de sueldo</h1>
      <form ref={formularioRef} onSubmit={enviar}>
        {trabajadores.length > 0 && (
          <label className="guardados">
            Cargar trabajador guardado
            <select value="" onChange={cargarTrabajador}>
              <option value="">Seleccionar…</option>
              {trabajadores.map((t, i) => (
                <option key={`${t.empresa_rut} ${t.rut}`} value={i}>
                  {t.nombre} ({t.empresa_nombre})
                </option>
              ))}
            </select>
          </label>
        )}

        <fieldset>
          <legend>Antecedentes</legend>
          <Campo
            etiqueta="Mes"
            name="periodo"
            type="month"
            pattern="\d{4}-\d{2}"
            placeholder="AAAA-MM"
          />
          <Campo etiqueta="Fecha de ingreso" name="fecha_ingreso" type="date" />
          <Campo etiqueta="Empresa" name="empresa_nombre" maxLength="100" />
          <CampoRut etiqueta="RUT empresa" name="empresa_rut" />
          <Campo etiqueta="Trabajador" name="trabajador_nombre" maxLength="100" />
          <CampoRut etiqueta="RUT trabajador" name="trabajador_rut" />
          <Campo etiqueta="Cargo" name="cargo" maxLength="100" />
          <label>
            Contrato
            <select name="contrato">
              <option value="INDEFINIDO">Indefinido</option>
              <option value="PLAZO_FIJO">Plazo fijo</option>
            </select>
          </label>
        </fieldset>

        <fieldset>
          <legend>Haberes</legend>
          <Numero etiqueta="Sueldo base ($)" name="sueldo_base" min="1" defaultValue="" />
          <Numero etiqueta="Días trabajados" name="dias_trabajados" min="1" max="30" defaultValue="30" />
          <Numero etiqueta="Jornada semanal (horas)" name="jornada_semanal" min="1" max="45" defaultValue="42" />
          <Numero etiqueta="Horas extra (50%)" name="horas_extra" step="0.5" />
          <Numero etiqueta="Otros haberes imponibles ($)" name="otros_imponibles" />
          <Numero etiqueta="Colación ($)" name="colacion" />
          <Numero etiqueta="Movilización ($)" name="movilizacion" />
          <Numero etiqueta="Asignación familiar ($)" name="asignacion_familiar" />
          <label className="casilla">
            <input type="checkbox" name="gratificacion_legal" defaultChecked />
            Gratificación legal (25% con tope)
          </label>
        </fieldset>

        <fieldset>
          <legend>Descuentos</legend>
          <label>
            AFP
            <select name="afp">
              {AFPS.map((afp) => (
                <option key={afp}>{afp}</option>
              ))}
            </select>
          </label>
          <label>
            Salud
            <select name="salud" value={salud} onChange={(e) => setSalud(e.target.value)}>
              <option value="FONASA">Fonasa</option>
              <option value="ISAPRE">Isapre</option>
            </select>
          </label>
          {salud === 'ISAPRE' && (
            <Campo
              etiqueta="Plan Isapre (UF)"
              name="plan_isapre_uf"
              type="number"
              min="0.001"
              step="0.001"
              value={planIsapre}
              onChange={(e) => setPlanIsapre(e.target.value)}
            />
          )}
          <Numero etiqueta="Anticipos y otros descuentos ($)" name="otros_descuentos" />
        </fieldset>

        {error && <p role="alert">{error}</p>}
        <button disabled={generando}>{generando ? 'Generando…' : 'Generar PDF'}</button>
      </form>
    </main>
  )
}
