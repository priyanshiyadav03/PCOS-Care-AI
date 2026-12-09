import React, { useState, useEffect, useRef } from "react";

const BASE =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000";


function formatPayload(results) {

  const payload = {};

  for (const key of ["a", "b"]) {

    const item = results[key];

    if (!item) continue;

    const prediction = item.prediction;

    if (![0, 1].includes(prediction?.prediction)) {
      continue;
    }

    payload[key] = {

      prediction: prediction.prediction,

      model_score: prediction.model_score,

      input_data: item.input_data || {},

      feature_explanations:
        item.explanation?.shap_consistency?.is_consistent === true
          ? item.explanation.feature_explanations || []
          : []

    };

  }

  return payload;

}


function InlineText({ text }) {

  return text.split(/(\*\*.*?\*\*)/g).map((part, index) =>

    part.startsWith("**") && part.endsWith("**")

      ? <strong key={index}>{part.slice(2, -2)}</strong>

      : <React.Fragment key={index}>{part}</React.Fragment>

  );

}


function SummaryText({ content }) {

  return (

    <div style={{ lineHeight: 1.8 }}>

      {content.split("\n").map((line, index) => {

        const text = line.trim();

        if (!text) return null;

        if (text.startsWith("## ")) {

          return (

            <h3
              key={index}
              style={{
                marginTop: "28px",
                marginBottom: "12px",
                color: "#e9d5ff"
              }}
            >
              {text.slice(3)}
            </h3>

          );

        }

        if (text.startsWith("- ")) {

          return (

            <div
              key={index}
              style={{
                paddingLeft: "12px",
                marginBottom: "8px"
              }}
            >
              • <InlineText text={text.slice(2)} />
            </div>

          );

        }

        return (

          <p key={index}>

            <InlineText text={text} />

          </p>

        );

      })}

    </div>

  );

}


function safeURL(value) {

  try {

    const url = new URL(value);

    return url.protocol === "https:"
      ? url.href
      : null;

  } catch {

    return null;

  }

}


export default function HealthSummary({ results }) {

  const [summary, setSummary] = useState(null);

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  const requestRef = useRef(null);

  const hasAssessment = ["a", "b"].some(

    key => [0, 1].includes(
      results[key]?.prediction?.prediction
    )

  );
  const ultrasound = results.c?.prediction;

  const hasUltrasound = [0, 1].includes(
  ultrasound?.prediction
);


  useEffect(() => {

    setSummary(null);

    setError("");

    setLoading(false);

    return () => {

      requestRef.current?.abort();

      requestRef.current = null;

    };

  }, [results]);


  async function generateSummary() {

    requestRef.current?.abort();

    const controller = new AbortController();

    requestRef.current = controller;

    setLoading(true);

    setError("");

    setSummary(null);

    const timeout = setTimeout(
      () => controller.abort(),
      60000
    );

    try {

      const payload = formatPayload(results);

      const response = await fetch(

        `${BASE}/api/summary/generate`,

        {

          method: "POST",

          headers: {
            "Content-Type": "application/json"
          },

          body: JSON.stringify(payload),

          signal: controller.signal

        }

      );

      const data = await response.json();

      if (!response.ok) {

        throw new Error(

          typeof data.detail === "string"

            ? data.detail

            : "Unable to generate your health summary."

        );

      }

      if (typeof data.summary !== "string") {

        throw new Error("Invalid summary response.");

      }

      if (requestRef.current === controller) {

        setSummary(data);

      }

    } catch (err) {

      if (requestRef.current === controller) {

        setError(

          err.name === "AbortError"

            ? "The request timed out. Please try again."

            : err.message

        );

      }

    } finally {

      clearTimeout(timeout);

      if (requestRef.current === controller) {

        setLoading(false);

        requestRef.current = null;

      }

    }

  }


  return (

    <section className="panel">

      <span className="eyebrow">

        YOUR HEALTH / PERSONALIZED GUIDANCE

      </span>

      <h2>✦ Your Personalized Health Summary</h2>

      <p>

        Understand your screening findings, explore

        areas that may need attention and discover

        practical ways to support your health.

      </p>
      {hasUltrasound && (

  <div
    className="panel"
    style={{ marginTop: "24px" }}
  >

    <span className="eyebrow">
      EXPERIMENTAL IMAGE ASSESSMENT
    </span>

    <h3>Ultrasound Findings</h3>

    <p>
      {ultrasound.prediction === 1
        ? "The experimental image model returned a Visible classification."
        : "The experimental image model returned a Not-visible classification."}
    </p>

    <div className="grid two">

      <div>

        <h3>Original Ultrasound</h3>

        <div className="preview">

          {ultrasound.original_image ? (

            <img
              src={ultrasound.original_image}
              alt="Original ultrasound"
            />

          ) : (
            "Image unavailable"
          )}

        </div>

      </div>

      <div>

        <h3>Highlighted Regions</h3>

        <div className="preview">

          {ultrasound.gradcam_available &&
           ultrasound.gradcam_image ? (

            <img
              src={ultrasound.gradcam_image}
              alt="Highlighted ultrasound regions"
            />

          ) : (
            "Heatmap currently unavailable"
          )}

        </div>

      </div>

    </div>

    <p>
      {ultrasound.gradcam_explanation}
    </p>

    <h3>Recommended Next Steps</h3>

    <p>

      Discuss your ultrasound findings with a
      qualified healthcare professional.
      Ultrasound images should be interpreted
      alongside symptoms and clinical findings.
    </p>

    <div className="notice">

      This experimental image assessment is not
      included in the overall PCOS screening
      conclusion. It cannot reliably confirm
      or rule out PCOS.

    </div>

  </div>

)}

      {!hasAssessment && (

        <div className="notice">

          Complete a symptoms or clinical assessment
          to generate your personalized health summary.

        </div>

      )}

      <button

        className="button"

        onClick={generateSummary}

        disabled={!hasAssessment || loading}

      >

        {loading

          ? "Preparing your health summary..."

          : summary

            ? "Refresh My Health Summary"

            : "Generate My Health Summary ✦"}

      </button>

      {loading && (

        <p className="muted" role="status">

          Reviewing your completed assessments...

        </p>

      )}

      {error && (

        <p className="error" role="alert">

          {error}

        </p>

      )}

      {summary && (

        <div style={{ marginTop: "24px" }}>

          <SummaryText content={summary.summary} />

          <h3>Medical References</h3>

          <p className="muted">

            Educational resources for further reading.

          </p>

          {(summary.sources || []).map((source, index) => {

            const url = safeURL(source.url);

            return (

              <div
                key={index}
                style={{ marginBottom: "16px" }}
              >

                <strong>{source.title}</strong>

                <p className="muted">

                  {source.organization}

                </p>

                {url && (

                  <a

                    href={url}

                    target="_blank"

                    rel="noopener noreferrer"

                    style={{ color: "#d8b4fe" }}

                  >

                    Read medical reference ↗

                  </a>

                )}

              </div>

            );

          })}

          <div className="notice">

            {summary.disclaimer}

          </div>

        </div>

      )}

    </section>

  );

}