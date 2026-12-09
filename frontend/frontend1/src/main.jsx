import Chatbot from './chatbot.jsx';
import HealthSummary from './HealthSummary.jsx';
import React, { useState, useEffect, createContext, useContext } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter, Routes, Route, NavLink, Link, useNavigate } from 'react-router-dom';
import './style.css';
const BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
async function api(path, body) {
    const r = await fetch(BASE + path, { ...(body ? { method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body) } : {}),
        signal: AbortSignal.timeout(180000) });
    if (!r.ok) {
        let d;
        try {
            d = await r.json();
        }
        catch { }
        throw Error(typeof d?.detail === 'string' ? d.detail : `Request failed (${r.status})`);
    }
    return r.json();
}
const A = ['Age (yrs)', 'BMI', 'Cycle(R/I)', 'Cycle length(days)', 'Weight gain(Y/N)', 'hair growth(Y/N)', 'Skin darkening (Y/N)', 'Hair loss(Y/N)', 'Pimples(Y/N)', 'Fast food (Y/N)', 'Reg.Exercise(Y/N)'];
const B = ['FSH(mIU/mL)', 'LH(mIU/mL)', 'AMH(ng/mL)', 'TSH (mIU/L)', 'PRL(ng/mL)', 'Vit D3 (ng/mL)', 'PRG(ng/mL)', 'Follicle No. (L)', 'Follicle No. (R)', 'Avg. F size (L) (mm)', 'Avg. F size (R) (mm)', 'Endometrium (mm)'];
const names = ['Age (years)', 'BMI', 'Cycle code (unverified)', 'Recorded cycle length (definition unverified)', 'Weight gain', 'Hair growth', 'Skin darkening', 'Hair loss', 'Pimples', 'Fast food', 'Regular exercise'];
const clinicalNames = ['FSH (mIU/mL)', 'LH (mIU/mL)', 'AMH (ng/mL)', 'TSH (mIU/L)', 'Prolactin (ng/mL)', 'Vitamin D3 (ng/mL)', 'Progesterone (ng/mL)', 'Left ovary follicle count', 'Right ovary follicle count', 'Left average follicle size (mm)', 'Right average follicle size (mm)', 'Endometrium thickness (mm)'];
const opts = { a: [['a_svm', 'SVM · primary', true], ['a_logistic_high_recall', 'Logistic regression · high recall', false]], b: [['b2_random_forest', 'Random forest · full clinical', true], ['b1_logistic_regression', 'Logistic regression · labs only', false], ['b2_logistic_high_recall', 'Logistic regression · high recall', false]] };
const Ctx = createContext();
const links = [
    ['/', 'Home'],
    ['/symptoms', 'Symptoms'],
    ['/clinical', 'Clinical'],
    ['/ultrasound', 'Ultrasound'],
    ['/dashboard', 'Results'],
    ['/chatbot', 'AI Assistant'],
    ['/about', 'About']
];
const modules = [['A', 'Symptom assessment', 'Explore symptoms and everyday habits.', '/symptoms'], ['B', 'Clinical assessment', 'Review measurements from a medical report.', '/clinical'], ['C', 'Ultrasound analysis', 'Upload an ultrasound image and explore experimental screening findings.', '/ultrasound']];
function Notice() {
    return <aside className="notice">Research prototype • Not a medical diagnosis. Use demonstration data only. A negative result does not rule out PCOS.</aside>;
}
function Home() {
    return <><section className="hero">
        <div><span className="eyebrow">WOMEN’S HEALTH / AWARENESS</span>
        <h1>Understand your health.<br /><em>Empower your journey.</em></h1><p>Learn about PCOS, explore your symptoms and medical measurements, and understand your screening findings.</p>
        <Link className="button" to="/symptoms">Start assessment →</Link> 
        <Link className="button secondary" to="/about">Learn about PCOS</Link></div>
        <div className="art"><img src="https://images.unsplash.com/photo-1559839734-2b71ea197ec2?auto=format&fit=crop&w=1000&q=85" alt="Illustrative portrait of a female healthcare professional"/>
        <div className="art-caption"><span>✦</span><div><b>Health, with clarity.</b><small>Women's wellness · Research prototype</small></div></div></div></section>
        <span className="eyebrow">YOUR HEALTH ASSESSMENTS</span><h2>Choose your assessment</h2><div className="grid">{modules.map(([id, title, desc, url]) => <Link className="tile" to={url} key={id}><div className={'module-picture picture-' + id} aria-hidden="true"/>
        <span className="letter">{id}</span><h3>{title}</h3><p>{desc}</p><strong>{id === 'C' ? 'Start image assessment' : 'Start screening'} →</strong></Link>)}</div><section className="wellness"><div className="wellness-photo" role="img" aria-label="Women's healthcare consultation"/><div><span className="eyebrow">KNOW YOUR HEALTH</span><h2>Every woman's health journey is different.</h2><p>Learn how symptoms and medical tests can help you discuss your health with a doctor.</p><Link className="button secondary" to="/about">Learn about PCOS →</Link></div></section>
        <section className="care-editorial"><div className="care-copy"><span className="eyebrow">SCIENCE MEETS COMPASSION</span><h2>Designed around women’s health.</h2><p>Learn about medical tests and their role in understanding PCOS. This research tool supports awareness, not medical decisions.</p><Link className="button secondary" to="/clinical">Explore clinical assessment →</Link></div><figure><img loading="lazy" src="https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&amp;fit=crop&amp;w=900&amp;q=85" alt="Illustrative portrait of a woman"/><figcaption>Women’s health awareness</figcaption></figure><figure><img loading="lazy" src="https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?auto=format&amp;fit=crop&amp;w=900&amp;q=85" alt="Illustrative healthcare setting"/><figcaption>Clinical research &amp; care</figcaption></figure></section>
        <section className="chat-home-banner">

        <div className="chat-home-content">

            <span className="eyebrow">
            HEALTH INFORMATION / SUPPORT
            </span>
             <h2>
            Your questions.<br />
            <em>Trusted knowledge.</em>
            </h2>
            <p>
            Ask questions about PCOS symptoms, hormonal health and everyday wellness.
            </p>

            <Link className="button" to="/chatbot">
            Start a conversation ✦
            </Link>

        </div>

        <div className="chat-home-art">

            <div className="chat-orbit orbit-one"/>
            <div className="chat-orbit orbit-two"/>

            <div className="chat-home-orb">✦</div>

            <div className="chat-floating-label label-one">
            ◈ Health information
            </div>

            <div className="chat-floating-label label-two">
            ▤ Medical references
            </div>
             <div className="chat-floating-label label-three">
            ✿ PCOS awareness
            </div>

        </div>

        </section>
        <section className="panel"><h2>How it works</h2>
        <div className="grid">{['Enter demonstration data', 'Complete your assessment', 'Understand your findings'].map((x, i) => <div key={x}><span className="letter">0{i + 1}</span><h3>{x}</h3></div>)}</div></section><Notice /></>;
}
function Assessment({ kind }) {
    const { setResults } = useContext(Ctx), nav = useNavigate();
    const model = opts[kind][0][0];
    const [values, setValues] = useState({}), [error, setError] = useState(''), [busy, setBusy] = useState(false), [height, H] = useState(''), [weight, W] = useState('');
    const fields = kind === 'a' ? A : model === 'b1_logistic_regression' ? B.slice(0, 7) : B;
    const supported = opts[kind].find(x => x[0] === model)[2];
    function set(k, v) { setValues(o => ({ ...o, [k]: v })); }
    async function submit(e) {
        e.preventDefault();
        setBusy(true);
        setError('');
        try {
            const input_data = Object.fromEntries(fields.map(k => [k, Number(values[k])]));
            const prediction = await api(`/api/model-${kind}/predict`, { input_data, model_key: model });
            let explanation = null, warning = '';
            if (supported)
                try {
                    explanation = await api(`/api/model-${kind}/explain`, { input_data });
                }
                catch (e) {
                    warning = 'Prediction succeeded; explanation unavailable: ' + e.message;
                }
            setResults(o => ({
                ...o,
                [kind]: {
                    prediction,
                    explanation,
                    warning,
                    input_data
                }
            }));
             nav('/dashboard');
        }
        catch (e) {
            setError(e.message + ' — please check your entries and try again.');
        }
        finally {
            setBusy(false);
        }
    }
       return <><span className="eyebrow">YOUR HEALTH / ASSESSMENT</span><h1>{kind === 'a' ? 'Symptom' : 'Medical report'} assessment</h1><Notice /><form className="panel" onSubmit={submit}><p>Enter demonstration information to explore your screening findings.</p>{kind === 'a' && <><div className="notice">Cycle codes 2 and 4 and recorded cycle length 0–12 are dataset fields with unverified clinical meanings. Do not interpret them as regular/irregular or actual menstrual interval.</div><div className="calculator"><label>Height (cm)<input type="number" min="1" value={height} onChange={e => H(e.target.value)}/></label><label>Weight (kg)<input type="number" min="1" value={weight} onChange={e => W(e.target.value)}/></label><button type="button" className="secondary button" disabled={!(+height > 0 && +weight > 0)} onClick={() => set('BMI', (+weight / (+height / 100) ** 2).toFixed(2))}>Calculate BMI</button></div></>}<div className="formgrid">{fields.map((k, i) => { const binary = kind === 'a' && i >= 4; const cycle = kind === 'a' && i === 2; return <label key={k}>{kind === 'a' ? names[i] : clinicalNames[i]}{binary || cycle ? <select required value={values[k] ?? ''} onChange={e => set(k, e.target.value)}><option value="">Choose</option>{(cycle ? [[2, 'Code 2'], [4, 'Code 4']] : [[0, 'No'], [1, 'Yes']]).map(([v, n]) => <option key={v} value={v}>{n}</option>)}</select> : <input required type="number" step={kind === 'a' && (i === 0 || i === 3) || kind === 'b' && k.startsWith('Follicle No.') ? '1' : 'any'} min={kind === 'a' ? [20, 12.4, 0, 0][i] : 0} max={kind === 'a' ? [48, 38.9, 4, 12][i] : undefined} value={values[k] ?? ''} onChange={e => set(k, e.target.value)}/>}</label>; })}</div>{error && <p role="alert" className="error">{error}</p>}<button className="button" disabled={busy}>{busy ? 'Preparing your findings…' : 'Run assessment →'}</button></form></>;
}
function UltrasoundResult({ item, technical = false }) {
    const p = item.prediction;
    const hasCam = p.gradcam_available && typeof p.gradcam_image === 'string' && p.gradcam_image.startsWith('data:image/png;base64,');
    return <article className="panel">
        <span className="eyebrow">ULTRASOUND / EXPERIMENTAL</span>
        <h2>Model classification: {p.prediction === 1 ? 'Visible' : 'Not-visible'}</h2>
        <p>This experimental classification cannot reliably confirm or rule out PCOS. It is separate from the symptom and medical report assessments.</p>
        <div className="grid two">
            <div><h3>Original image</h3><div className="preview"><img src={p.original_image} alt="Uploaded ultrasound" /></div></div>
            <div><h3>{technical ? 'Grad-CAM overlay' : 'Highlighted image'}</h3><div className="preview">{hasCam ? <img src={p.gradcam_image} alt="Experimental model attention overlay" /> : 'Heatmap unavailable for this image'}</div></div>
        </div>
        <p>{hasCam ? 'Highlighted areas influenced the model output. They are not confirmed cysts or medically verified regions.' : 'The model did not produce an informative heatmap for this image.'}</p>
        {technical && <><p>Visible-class score: {Number(p.model_score_percentage).toFixed(2)}% (not a clinical probability).</p><p>Threshold: {p.threshold} · Grad-CAM target: {p.gradcam_target}</p><p>Verified evaluation pending.</p></>}
    </article>;
}
function Ultrasound() {
    const { results, setResults } = useContext(Ctx);
    const [file, F] = useState(null), [url, U] = useState(''), [err, E] = useState(''), [busy, setBusy] = useState(false);
    const request = React.useRef(null);
    useEffect(() => () => { request.current?.abort(); request.current = null; }, []);
    useEffect(() => {
        if (!file) { U(''); return; }
        const u = URL.createObjectURL(file); U(u);
        return () => URL.revokeObjectURL(u);
    }, [file]);
    function removeResult() { setResults(old => { const next = { ...old }; delete next.c; return next; }); }
    function choose(f) {
        if (!f || busy) return;
        if (!['image/jpeg', 'image/png'].includes(f.type) || !f.size || f.size > 10 * 1024 * 1024) { E('Choose a JPG or PNG under 10 MB.'); return; }
        E(''); F(f); removeResult();
    }
    async function analyze() {
        if (!file || request.current) return;
        const controller = new AbortController(); request.current = controller;
        const timer = setTimeout(() => controller.abort(), 180000);
        setBusy(true); E(''); removeResult();
        try {
            const form = new FormData(); form.append('file', file);
            const r = await fetch(BASE + '/api/model-c/predict', { method: 'POST', body: form, signal: controller.signal });
            const p = await r.json();
            if (!r.ok) throw Error(typeof p.detail === 'string' ? p.detail : 'Unable to analyze image.');
            if (![0, 1].includes(p.prediction) || typeof p.original_image !== 'string' || !p.original_image.startsWith('data:image/png;base64,')) throw Error('Unexpected assessment response.');
            if (request.current === controller) setResults(old => ({ ...old, c: { prediction: p, input_data: {}, explanation: null } }));
        } catch (e) {
            if (request.current === controller) E(controller.signal.aborted ? 'Analysis timed out. Please try again.' : e.message);
        } finally {
            clearTimeout(timer);
            if (request.current === controller) { request.current = null; setBusy(false); }
        }
    }
    return <><span className="eyebrow">ULTRASOUND / ASSESSMENT</span><h1>Ultrasound analysis</h1><Notice />
        <div className="panel"><p className="notice">Experimental assessment. Use de-identified demonstration images only. Images are sent to the backend for analysis.</p>
            <div className="drop" onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); choose(e.dataTransfer.files[0]); }}>
                <h3>Drop a demonstration image here</h3><input type="file" accept="image/png,image/jpeg" disabled={busy} onChange={e => { choose(e.target.files[0]); e.target.value = ''; }} />
                {file && <p>{file.name}</p>}{err && <p role="alert" className="error">{err}</p>}
            </div>
            {!results.c && <div className="grid two"><div className="preview">{url ? <img src={url} alt="Selected ultrasound preview" /> : 'Original image preview'}</div><div className="preview">{busy ? 'Preparing image assessment…' : 'Highlighted image will appear after analysis, if available'}</div></div>}
            {file && <button className="button secondary" disabled={busy} onClick={() => { F(null); E(''); removeResult(); }}>Remove image</button>}{' '}
            <button className="button" disabled={!file || busy} onClick={analyze}>{busy ? 'Analyzing ultrasound…' : 'Analyze ultrasound'}</button>
        </div>
           {results.c && <><UltrasoundResult item={results.c} /><Link className="button" to="/dashboard">View health dashboard →</Link></>}
    </>;
}
function TechnicalResult({ item, kind }) {
    const p = item.prediction;
    const e = item.explanation;
    const score = Number(p.model_score_percentage ?? p.model_score * 100);
    const features = e?.feature_explanations || [];
    const max = Math.max(...features.map(f => Math.abs(f.shap_value)), 0.00001);
    const isSymptom = kind === 'a';
    return (<article className="panel">
      <span className="eyebrow">{isSymptom ? 'SYMPTOM ASSESSMENT' : 'MEDICAL REPORT ASSESSMENT'}</span>
      <h2>{p.prediction === 1 ? 'PCOS-associated pattern identified' : 'Positive screening pattern not identified'}</h2>
      <div className="score">{Number.isFinite(score) ? score.toFixed(2) + '%' : 'Unavailable'}</div>
      <p>Experimental screening score. This is not your probability of having PCOS.</p>
      <p>{p.prediction === 1 ? 'Your submitted information shows a pattern that may be associated with PCOS.' : 'Your submitted information did not produce a positive screening pattern. This does not rule out PCOS.'}</p>
      {item.warning && <p className="muted">Detailed screening explanation is unavailable.</p>}
      <details style={{ marginTop: '20px' }}>
        <summary style={{ cursor: 'pointer' }}>View detailed screening analysis</summary>
        <div style={{ marginTop: '18px' }}>
          <p>Screening model: {p.model_name}</p>
          <p>Classification threshold: {p.threshold}</p>
          {features.length > 0 && (<>
              <h3>Factors influencing your result</h3>
              <p>These contributions explain the screening output, not the medical causes of PCOS.</p>
              <div className="shap">
                {features.map((f, i) => (<div className="shaprow" key={i}>
                    <span>{f.display_name || f.feature}</span>
                    <div className="axis">
                     <i style={{ width: `${Math.abs(f.shap_value) / max * 50}%`, left: f.shap_value >= 0 ? '50%' : `${50 - Math.abs(f.shap_value) / max * 50}%`, background: f.shap_value >= 0 ? '#7547b8' : '#d77ba9' }}/>
                    </div>
                    <small>{Number(f.shap_value).toFixed(4)}</small>
                  </div>))}
              </div>
              <p>Explanation consistency: {e.shap_consistency?.is_consistent === true ? 'Passed' : e.shap_consistency?.is_consistent === false ? 'Check failed' : 'Not reported'}</p>
            </>)}
        </div>
      </details>
    </article>);
}
function Result({ item, kind }) {
    const positive = item.prediction.prediction === 1;
    return (
        <article className="panel">
            <span className="eyebrow">{kind === 'a' ? 'SYMPTOM ASSESSMENT' : 'MEDICAL REPORT ASSESSMENT'}</span>
            <h2>{positive ? 'PCOS-associated pattern identified' : 'No positive screening pattern identified'}</h2>
            <p>{positive ? 'Your submitted information shows a pattern that may be associated with PCOS. A healthcare professional can help evaluate these findings.' : 'Your submitted information did not produce a positive screening pattern. This does not rule out PCOS.'}</p>
        </article>
    );
}
function Dashboard() {
    const { results, setResults } = useContext(Ctx);
    const summaryResults = React.useMemo(() => ({ ...(results.a ? { a: results.a } : {}), ...(results.b ? { b: results.b } : {}) }), [results.a, results.b]);
    const a = results.a?.prediction;
    const b = results.b?.prediction;
     let heading = results.c ? 'Experimental ultrasound assessment only' : 'No assessments completed';
    if (a && b) {
        if (a.prediction === 1 && b.prediction === 1) {
            heading = 'PCOS-associated screening pattern';
        }
        else if (a.prediction === 0 && b.prediction === 0) {
            heading = 'No positive screening pattern identified';
        }
        else {
            heading = 'Inconclusive screening pattern';
        }
    }
    else if (a || b) {
        heading = 'Partial health assessment';
    }
    return (<>
     <span className="eyebrow">YOUR SESSION / HEALTH RESULTS</span>
      <h1>Your Health Dashboard</h1>
      <Notice />
      <div className="panel">
        <h2>{heading}</h2>
        <p>Review your completed assessments to better understand your health findings. Each assessment provides different information and does not establish a medical diagnosis.</p>
        <button className="button secondary" onClick={() => setResults({})}>Clear session</button>
      </div>
      {['a', 'b'].map(key => results[key] ? (<Result key={key} kind={key} item={results[key]}/>) : (<Link key={key} className="tile" to={key === 'a' ? '/symptoms' : '/clinical'}>
          Complete {key === 'a' ? 'Symptom Assessment' : 'Medical Report Assessment'} →
        </Link>))}
      {results.c ? <UltrasoundResult item={results.c} /> : <Link className="tile" to="/ultrasound">Explore experimental ultrasound assessment →</Link>}
      <HealthSummary results={summaryResults}/>
    </>);
}
const metrics = [['A · SVM', 86.24, 83.87, 72.22, 93.15, 77.61, 88.36, 68, 5, 10, 26], ['A · High recall LR', 68.81, 51.61, 88.89, 58.90, 65.31, 88.74, 43, 30, 4, 32], ['B · Labs LR', 66.97, 50, 44.44, 78.08, 47.06, 61.45, 57, 16, 20, 16], ['B · Random forest', 88.99, 87.50, 77.78, 94.52, 82.35, 89.57, 69, 4, 8, 28], ['B · High recall LR', 70.64, 53.23, 91.67, 60.27, 67.35, 89.65, 44, 29, 3, 33]];
function Performance() { const { results } = useContext(Ctx); return <><span className="eyebrow">RESEARCH / EVALUATION</span><h1>Model performance</h1><Notice /><div className="panel"><p>Previously reported internal test results (109 records). Verify against the saved evaluation CSV files before final presentation. No external clinical validation.</p><div className="scroll"><table><thead><tr>{['Model', 'Accuracy', 'Precision', 'Recall', 'Specificity', 'F1', 'ROC-AUC'].map(x => <th key={x}>{x}</th>)}</tr></thead><tbody>{metrics.map(m => <tr key={m[0]}><th>{m[0]}</th>{m.slice(1, 7).map((v, i) => <td key={i}>{v.toFixed(2)}%</td>)}</tr>)}</tbody></table></div><h2>Accuracy comparison</h2>{metrics.map(m => <div className="metric" key={m[0]}><span>{m[0]}</span><div><i style={{ width: m[1] + '%' }}/></div><b>{m[1]}%</b></div>)}</div><div className="grid">{metrics.map(m => <div className="panel" key={m[0]}><h3>{m[0]}</h3><p>Confusion matrix · actual rows, predicted columns</p><div className="matrix">{m.slice(7).map((v, i) => <div key={i}>{['TN', 'FP', 'FN', 'TP'][i]}<strong>{v}</strong></div>)}</div></div>)}</div><div className="panel">Model C · verified evaluation pending. ROC curves are not shown because curve coordinates are unavailable.</div><div className="panel"><h2>System architecture</h2><div className="flow">React → FastAPI → ML models → Explainability → Results</div><p>Model A: SVM. Model B: Random Forest. Model C: experimental CNN. SHAP explains supported model outputs. Grad-CAM provides image overlays when available. The chatbot uses RAG, ChromaDB and Qwen. The health summary uses rule-based generation.</p><p>Small internal datasets, unverified cycle encodings, possible bias and lack of external validation limit interpretation. Scores are not fused.</p></div><h2>Current session: technical analysis</h2>{['a', 'b'].map(key => results[key] ? <TechnicalResult key={key} kind={key} item={results[key]}/> : null)}{results.c && <UltrasoundResult item={results.c} technical />}{!results.a && !results.b && !results.c && <p>No assessments completed in this session.</p>}</>; }
function About() { return <><span className="eyebrow">HEALTH / AWARENESS</span><h1>About PCOS Care AI</h1><div className="panel"><h2>What is PCOS?</h2><p>Polycystic ovary syndrome is a hormonal condition that can affect ovulation and androgen levels. Symptoms may include irregular periods, acne and excess hair growth. Ultrasound findings alone do not establish a diagnosis. A qualified clinician evaluates symptoms, tests and other possible causes.</p></div><div className="panel"><h2>Understanding your health</h2><p>PCOS can affect people differently. Keeping track of symptoms and discussing concerns with a qualified healthcare professional may help you understand your health.</p><h3>Everyday wellness</h3><p>Balanced meals, regular physical activity and adequate sleep can support general health. Your healthcare professional can help you decide what is appropriate for you.</p><h3>About this tool</h3><p>This research prototype uses demonstration data and is not a substitute for medical care. Experimental ultrasound assessment is available for research demonstrations only.</p></div><Notice /></>; }
function App() {
    const [results, setResults] = useState({});
    return <Ctx.Provider value={{ results, setResults }}><BrowserRouter><header><Link className="brand" to="/">
        <span>✿</span> PCOS Care AI</Link><nav>{links.map(([p, n]) => <NavLink end={p === '/'} key={p} to={p}>{n}</NavLink>)}</nav></header><main><Routes><Route path="/" element={<Home />}/>
        <Route path="/symptoms" element={<Assessment key="a" kind="a"/>}/>
        <Route path="/clinical" element={<Assessment key="b" kind="b"/>}/>
        <Route path="/ultrasound" element={<Ultrasound />}/>
        
        <Route path="/dashboard" element={<Dashboard />}/>
        <Route path="/performance" element={<Performance />}/>
        <Route path="/about" element={<About />}/>
        <Route path="/chatbot" element={<Chatbot />}/>
        <Route path="*" element={<Home />}/>
        </Routes>
        </main>
        <footer>PCOS Care AI · Research prototype · Not for clinical use <span> · </span><Link to="/performance" style={{ color: 'inherit', textDecoration: 'underline' }}>Research &amp; Model Evaluation</Link></footer></BrowserRouter></Ctx.Provider>;
}
;
createRoot(document.getElementById('root')).render(<App />);