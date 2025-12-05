import { useState } from "react";

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setResult(null);
    setError("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!file) {
      setError("Lütfen bir fiş/fatura görseli seçin.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setResult(null);

      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch("http://localhost:8000/api/ocr/receipt", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Sunucudan hata döndü");
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      console.error(err);
      setError("İşlem sırasında bir hata oluştu.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        maxWidth: "800px",
        margin: "0 auto",
        padding: "24px",
        fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, sans-serif",
      }}
    >
      <h1>Receipt OCR Servisi</h1>
      <p>
        Bir fiş/fatura görseli yükleyin, backend OCR ile işlesin ve alanları JSON
        olarak göstersin.
      </p>

      <form onSubmit={handleSubmit} style={{ marginTop: "16px" }}>
        <input type="file" accept="image/*" onChange={handleFileChange} />
        <button
          type="submit"
          style={{ marginLeft: "8px", padding: "4px 12px", cursor: "pointer" }}
        >
          Gönder
        </button>
      </form>

      {loading && <p style={{ marginTop: "12px" }}>İşleniyor...</p>}
      {error && (
        <p style={{ marginTop: "12px", color: "red", whiteSpace: "pre-wrap" }}>
          {error}
        </p>
      )}

      {result && (
        <div style={{ marginTop: "24px" }}>
          <h2>Özet Bilgiler</h2>
          <pre
            style={{
              background: "#f4f4f4",
              padding: "12px",
              borderRadius: "6px",
              overflowX: "auto",
            }}
          >
{JSON.stringify(
  {
    merchant_name: result.merchant_name,
    date: result.date,
    time: result.time,
    total: result.total,
    vat_total: result.vat_total,
  },
  null,
  2
)}
          </pre>

          <h2>Ham Metin (raw_text)</h2>
          <textarea
            readOnly
            value={result.raw_text || ""}
            rows={12}
            style={{ width: "100%", marginTop: "8px" }}
          />
        </div>
      )}
    </div>
  );
}

export default App;
