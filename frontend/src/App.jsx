import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [listening, setListening] = useState(false);
  const [voiceText, setVoiceText] = useState("");
  const [voiceError, setVoiceError] = useState("");
  const [autoSendVoice, setAutoSendVoice] = useState(false);
  const [mediaRecorder, setMediaRecorder] = useState(null);
  const [transcribing, setTranscribing] = useState(false);

  const quickActions = [
    "Muestra los primeros 10 clientes con su NIT y nombre completo",
    "Muestra los primeros 10 automóviles con placa, color y modelo",
    "Muestra las primeras 10 facturas con fecha de emisión y valor total"
  ];

  function normalizeVoiceText(text) {
    if (!text) return "";

    let cleaned = text.trim();

    const replacements = {
      "n i t": "NIT",
      "ene i te": "NIT",
      "nit": "NIT",
      "vehiculo": "vehículo",
      "vehiculos": "vehículos",
      "ordenes": "órdenes",
      "facturacion": "facturación",
      "emision": "emisión",
      "diez": "10",
      "cinco": "5",
      "veinte": "20",
      "primeros diez": "primeros 10",
      "primeras diez": "primeras 10",
      "guion": "-",
      "guión": "-",
      "punto": ".",
      "coma": ",",
      "p 888 xxx": "P-888XXX",
      "p ochocientos ochenta y ocho x x x": "P-888XXX",
      "p 123 abc": "P123ABC",
      "uno dos tres cuatro cinco seis guion siete": "123456-7",
      "uno dos tres cuatro cinco seis guión siete": "123456-7"
    };

    Object.keys(replacements).forEach((key) => {
      const regex = new RegExp(key, "gi");
      cleaned = cleaned.replace(regex, replacements[key]);
    });

    cleaned = cleaned.replace(/\s+/g, " ").trim();

    return cleaned;
  }

  async function askQuestion(customQuestion = null) {
    const finalQuestion = customQuestion || question;

    if (!finalQuestion.trim()) {
      alert("Escribe una pregunta primero.");
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          question: finalQuestion,
          execute: true
        })
      });

      const data = await response.json();
      setResult(data);
    } catch (error) {
      setResult({
        question: finalQuestion,
        generated_sql: "",
        is_safe: false,
        validation_message: "No se pudo conectar con la API.",
        executed: false,
        columns: [],
        rows: [],
        row_count: 0,
        error: "Verifica que FastAPI esté corriendo en http://127.0.0.1:8000"
      });
    } finally {
      setLoading(false);
    }
  }

  async function startVoice() {
    try {
      setVoiceText("");
      setVoiceError("");

      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

      const recorder = new MediaRecorder(stream, {
        mimeType: "audio/webm"
      });

      const chunks = [];

      recorder.onstart = () => {
        setListening(true);
        setVoiceText("Grabando... habla ahora.");
      };

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunks.push(event.data);
        }
      };

      recorder.onstop = async () => {
        setListening(false);
        setTranscribing(true);
        setVoiceText("Transcribiendo audio con Whisper local...");

        stream.getTracks().forEach((track) => track.stop());

        const audioBlob = new Blob(chunks, { type: "audio/webm" });
        const formData = new FormData();
        formData.append("file", audioBlob, "voice.webm");

        try {
          const response = await fetch(`${API_URL}/transcribe`, {
            method: "POST",
            body: formData
          });

          const data = await response.json();

          if (!data.ok) {
            setVoiceError(data.error || "No se pudo transcribir el audio.");
            setVoiceText("");
            return;
          }

          const detectedText = normalizeVoiceText(data.text || "");

          if (!detectedText.trim()) {
            setVoiceError("No se detectó texto en el audio. Intenta hablar más claro.");
            setVoiceText("");
            return;
          }

          setVoiceText(detectedText);
          setQuestion(detectedText);

          if (autoSendVoice) {
            askQuestion(detectedText);
          }
        } catch (error) {
          setVoiceError("No se pudo conectar con /transcribe. Verifica que FastAPI esté corriendo.");
          setVoiceText("");
        } finally {
          setTranscribing(false);
        }
      };

      recorder.start();
      setMediaRecorder(recorder);

    } catch (error) {
      setListening(false);
      setVoiceError("No se pudo usar el micrófono. Revisa permisos del navegador.");
    }
  }

  function stopVoice() {
    if (mediaRecorder && mediaRecorder.state !== "inactive") {
      mediaRecorder.stop();
    }
  }

  function speakResult() {
    if (!result) return;

    let text = "";

    if (result.error) {
      text = "Ocurrió un error al consultar la información.";
    } else if (!result.is_safe) {
      text = "La consulta fue bloqueada por seguridad.";
    } else {
      text = `Consulta ejecutada correctamente. Se encontraron ${result.row_count} registros.`;
    }

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "es-MX";
    window.speechSynthesis.speak(utterance);
  }

  function VoicePanel() {
    if (!listening && !voiceText && !voiceError && !transcribing) {
      return null;
    }

    return (
      <div className="voice-panel">
        <div className="voice-status">
          <span className={listening || transcribing ? "voice-dot active" : "voice-dot"}></span>
          <strong>
            {listening
              ? "Grabando voz..."
              : transcribing
                ? "Transcribiendo con Whisper local..."
                : "Texto detectado por voz"}
          </strong>
        </div>

        {voiceText && (
          <p className="voice-text">
            {voiceText}
          </p>
        )}

        {voiceError && (
          <p className="voice-error">
            {voiceError}
          </p>
        )}

        <div className="voice-options">
          <label>
            <input
              type="checkbox"
              checked={autoSendVoice}
              onChange={(e) => setAutoSendVoice(e.target.checked)}
            />
            Enviar automáticamente después de transcribir
          </label>

          {voiceText && !listening && !transcribing && voiceText !== "Grabando... habla ahora." && (
            <button onClick={() => askQuestion(voiceText)} disabled={loading}>
              Usar este texto
            </button>
          )}
        </div>
      </div>
    );
  }

  const hasResult = !!result;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-mark" title="DonaldIA">
          <span>DI</span>
        </div>

        <div className="side-icons">
          <button title="Nueva consulta">＋</button>
          <button title="Explorar">⌕</button>
          <button title="Historial">◌</button>
          <button title="Código SQL">⌘</button>
        </div>

        <div className="sidebar-user">
          <div className="user-pill">CB</div>
        </div>
      </aside>

      <main className="main-area">
        <div className="top-right-status">
          <span className="status-dot"></span>
          <span>IA local activa</span>
        </div>

        {!hasResult && (
          <>
            <section className="hero-section">
              <h1>Ready for your query.</h1>
              <p>
                Consulta clientes, vehículos, facturas y órdenes de trabajo
                usando lenguaje natural.
              </p>
            </section>

            <section className="prompt-shell">
              <div className="prompt-row">
                <button className="left-plus" title="Limpiar" onClick={() => {
                  setQuestion("");
                  setVoiceText("");
                  setVoiceError("");
                }}>
                  ＋
                </button>

                <textarea
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Escribe tu consulta..."
                />

                <div className="prompt-controls">
                  <span className="mode-pill">SQL Mode</span>

                  <button
                    className="voice-button"
                    onClick={listening ? stopVoice : startVoice}
                    disabled={loading || transcribing}
                    title={listening ? "Detener grabación" : "Grabar voz"}
                  >
                    {transcribing ? "…" : listening ? "■" : "🎙"}
                  </button>

                  <button
                    className="send-button"
                    onClick={() => askQuestion()}
                    disabled={loading}
                    title="Consultar"
                  >
                    {loading ? "..." : "➜"}
                  </button>
                </div>
              </div>

              <VoicePanel />
            </section>

            <section className="quick-actions">
              <button onClick={() => askQuestion(quickActions[0])}>
                👤 Consultar clientes
              </button>
              <button onClick={() => askQuestion(quickActions[1])}>
                🚗 Consultar vehículos
              </button>
              <button onClick={() => askQuestion(quickActions[2])}>
                🧾 Consultar facturas
              </button>
            </section>
          </>
        )}

        {hasResult && (
          <>
            <section className="hero-section compact">
              <h1>DonaldIA response</h1>
              <p>
                La consulta fue procesada. Aquí tienes el resultado, el SQL generado
                y la salida de la base de datos.
              </p>
            </section>

            <section className="prompt-shell compact-shell">
              <div className="prompt-row">
                <button className="left-plus" title="Nueva consulta" onClick={() => {
                  setResult(null);
                  setQuestion("");
                  setVoiceText("");
                  setVoiceError("");
                }}>
                  ＋
                </button>

                <textarea
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Escribe otra consulta..."
                />

                <div className="prompt-controls">
                  <button
                    className="voice-button"
                    onClick={listening ? stopVoice : startVoice}
                    disabled={loading || transcribing}
                    title={listening ? "Detener grabación" : "Grabar voz"}
                  >
                    {transcribing ? "…" : listening ? "■" : "🎙"}
                  </button>

                  <button
                    className="send-button"
                    onClick={() => askQuestion()}
                    disabled={loading}
                    title="Consultar"
                  >
                    {loading ? "..." : "➜"}
                  </button>
                </div>
              </div>

              <VoicePanel />
            </section>

            <section className="results-stack">
              <div className="result-card">
                <div className="card-header">
                  <div>
                    <span className="label">Pregunta</span>
                    <h3>Consulta enviada</h3>
                  </div>
                </div>
                <p className="plain-text">{result.question || question}</p>
              </div>

              <div className="result-card">
                <div className="card-header">
                  <div>
                    <span className="label">Estado</span>
                    <h3>Resultado de DonaldIA</h3>
                  </div>

                  <div className={result.is_safe ? "safe-badge" : "blocked-badge"}>
                    {result.is_safe ? "Segura" : "Bloqueada"}
                  </div>
                </div>

                <p className="summary-text">
                  {result.error
                    ? "Ocurrió un problema al ejecutar la solicitud."
                    : result.is_safe
                      ? `Consulta ejecutada correctamente. Registros encontrados: ${result.row_count ?? 0}.`
                      : "La solicitud fue bloqueada por la política de seguridad."}
                </p>

                {result.validation_message && (
                  <div className="info-box">{result.validation_message}</div>
                )}

                {result.error && (
                  <div className="error-box">{result.error}</div>
                )}

                <div className="result-tools">
                  <button onClick={speakResult}>🔊 Leer respuesta</button>
                  {result.generated_sql && (
                    <button onClick={() => navigator.clipboard.writeText(result.generated_sql)}>
                      Copiar SQL
                    </button>
                  )}
                </div>

                {result.generated_sql && (
                  <div className="panel-block">
                    <div className="panel-title">SQL generado</div>
                    <pre>{result.generated_sql}</pre>
                  </div>
                )}

                {result.columns && result.columns.length > 0 && (
                  <div className="panel-block">
                    <div className="panel-title">
                      Resultados
                      <span>{result.row_count ?? 0} registros</span>
                    </div>

                    <div className="table-wrap">
                      <table>
                        <thead>
                          <tr>
                            {result.columns.map((column) => (
                              <th key={column}>{column}</th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {result.rows.map((row, rowIndex) => (
                            <tr key={rowIndex}>
                              {result.columns.map((column) => (
                                <td key={column}>
                                  {row[column] === null ? "NULL" : String(row[column])}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>

                    {result.rows.length === 0 && (
                      <div className="empty-box">
                        La consulta se ejecutó correctamente, pero no devolvió registros.
                      </div>
                    )}
                  </div>
                )}
              </div>
            </section>
          </>
        )}
      </main>
    </div>
  );
}

export default App;
