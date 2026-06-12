import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/client';

export default function ExamsPage() {
  const { user } = useAuth();
  const [exams, setExams] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeExam, setActiveExam] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [showCreate, setShowCreate] = useState(false);
  const [courses, setCourses] = useState([]);
  const [examForm, setExamForm] = useState({ title: '', course_id: '', passing_score: 70 });
  const [showAddQ, setShowAddQ] = useState(null);
  const [qForm, setQForm] = useState({ question_text: '', option_a: '', option_b: '', option_c: '', option_d: '', correct_option: 'a' });
  const canEdit = ['admin', 'direccion', 'tecnico'].includes(user?.role);
  const isOperario = user?.role === 'operario';

  useEffect(() => { loadExams(); }, []);

  const loadExams = async () => {
    try { const res = await api.get('/exams'); setExams(res.data); }
    catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  const startExam = async (exam) => {
    try {
      const res = await api.get(`/exams/${exam.id}`);
      setActiveExam(res.data);
      setAnswers({});
      setResult(null);
    } catch (err) { console.error(err); }
  };

  const submitExam = async () => {
    try {
      const res = await api.post(`/exams/${activeExam.id}/submit`, { answers });
      setResult(res.data);
    } catch (err) { console.error(err); }
  };

  const handleCreateExam = async (e) => {
    e.preventDefault();
    try {
      await api.post('/exams', { ...examForm, course_id: parseInt(examForm.course_id), passing_score: parseInt(examForm.passing_score) });
      setShowCreate(false);
      loadExams();
    } catch (err) { console.error(err); }
  };

  const handleAddQuestion = async (e) => {
    e.preventDefault();
    try {
      await api.post(`/exams/${showAddQ}/questions`, { ...qForm, position: 0 });
      setShowAddQ(null);
      setQForm({ question_text: '', option_a: '', option_b: '', option_c: '', option_d: '', correct_option: 'a' });
      loadExams();
    } catch (err) { console.error(err); }
  };

  const openCreateExam = async () => {
    try { const res = await api.get('/courses'); setCourses(res.data); } catch (e) {}
    setShowCreate(true);
  };

  // Exam taking view
  if (activeExam && !result) {
    return (
      <div className="animate-fade-in" style={{ maxWidth: 700, margin: '0 auto' }}>
        <h1 style={{ fontSize: 'var(--font-2xl)', fontWeight: 800, marginBottom: 'var(--space-2)' }}>📝 {activeExam.title}</h1>
        <div className="progress-bar mb-6" style={{ height: 8 }}>
          <div className="progress-fill" style={{ width: `${(Object.keys(answers).length / activeExam.questions.length) * 100}%` }} />
        </div>
        <p className="text-secondary mb-6">{Object.keys(answers).length} de {activeExam.questions.length} respondidas · Nota mínima: {activeExam.passing_score}%</p>

        <div className="flex flex-col gap-6">
          {activeExam.questions.map((q, idx) => (
            <div key={q.id} className="card animate-slide-up" style={{ animationDelay: `${idx * 50}ms` }}>
              <h3 style={{ fontSize: 'var(--font-base)', fontWeight: 600, marginBottom: 'var(--space-4)' }}>
                {idx + 1}. {q.question_text}
              </h3>
              <div className="flex flex-col gap-2">
                {['a', 'b', 'c', 'd'].map(opt => (
                  <label key={opt} style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-3)', padding: 'var(--space-3)', borderRadius: 'var(--radius-md)', border: `1px solid ${answers[q.id] === opt ? 'var(--accent-primary)' : 'var(--border-subtle)'}`, background: answers[q.id] === opt ? 'rgba(38, 166, 210, 0.08)' : 'transparent', cursor: 'pointer', transition: 'all 150ms ease' }}>
                    <input type="radio" name={`q-${q.id}`} value={opt} checked={answers[q.id] === opt} onChange={() => setAnswers({...answers, [q.id]: opt})} style={{ accentColor: 'var(--accent-primary)' }} />
                    <span style={{ fontWeight: 600, minWidth: 20 }}>{opt.toUpperCase()})</span>
                    <span>{q[`option_${opt}`]}</span>
                  </label>
                ))}
              </div>
            </div>
          ))}
        </div>

        <div className="flex gap-4 justify-between mt-6">
          <button className="btn" onClick={() => { setActiveExam(null); setAnswers({}); }}>Cancelar</button>
          <button className="btn btn-primary btn-lg" onClick={submitExam} disabled={Object.keys(answers).length < activeExam.questions.length}>
            Enviar Examen ({Object.keys(answers).length}/{activeExam.questions.length})
          </button>
        </div>
      </div>
    );
  }

  // Result view
  if (result) {
    return (
      <div className="animate-scale-in" style={{ maxWidth: 500, margin: '0 auto', textAlign: 'center', paddingTop: 'var(--space-12)' }}>
        <div style={{ fontSize: '5rem', marginBottom: 'var(--space-4)' }}>{result.passed ? '🎉' : '😔'}</div>
        <h1 style={{ fontSize: 'var(--font-2xl)', fontWeight: 800, marginBottom: 'var(--space-2)' }}>{result.passed ? '¡Aprobado!' : 'No aprobado'}</h1>
        <div style={{ fontSize: 'var(--font-3xl)', fontWeight: 800, background: result.passed ? 'linear-gradient(135deg, hsl(150, 60%, 45%), hsl(170, 70%, 45%))' : 'linear-gradient(135deg, hsl(0, 75%, 55%), hsl(35, 90%, 55%))', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', marginBottom: 'var(--space-2)' }}>
          {result.score}%
        </div>
        <p className="text-secondary mb-6">Nota mínima: {activeExam?.passing_score}%</p>
        <button className="btn btn-primary btn-lg" onClick={() => { setActiveExam(null); setResult(null); }}>Volver a Exámenes</button>
      </div>
    );
  }

  // Exam list
  return (
    <div className="animate-fade-in" style={{ maxWidth: 1200 }}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 style={{ fontSize: 'var(--font-2xl)', fontWeight: 800, marginBottom: 4 }}>Exámenes</h1>
          <p className="text-secondary text-sm">{exams.length} examen{exams.length !== 1 ? 'es' : ''} disponible{exams.length !== 1 ? 's' : ''}</p>
        </div>
        {canEdit && <button className="btn btn-primary" onClick={openCreateExam}>+ Nuevo Examen</button>}
      </div>

      {loading ? (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 'var(--space-4)' }}>
          {[1,2].map(i => <div key={i} className="skeleton" style={{ height: 140, borderRadius: 14 }} />)}
        </div>
      ) : exams.length === 0 ? (
        <div className="empty-state"><div className="empty-state-icon">📝</div><p className="empty-state-text">No hay exámenes disponibles</p></div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 'var(--space-4)' }}>
          {exams.map((exam, i) => (
            <div key={exam.id} className="card animate-slide-up" style={{ animationDelay: `${i * 50}ms` }}>
              <h3 style={{ fontSize: 'var(--font-md)', fontWeight: 600, marginBottom: 'var(--space-2)' }}>📝 {exam.title}</h3>
              <div className="flex gap-3 mb-4">
                <span className="badge" style={{ background: 'var(--surface-glass)', border: '1px solid var(--border-subtle)' }}>❓ {exam.question_count} preguntas</span>
                <span className="badge" style={{ background: 'var(--surface-glass)', border: '1px solid var(--border-subtle)' }}>🎯 {exam.passing_score}% mínimo</span>
              </div>
              <div className="flex gap-2">
                {isOperario && exam.question_count > 0 && <button className="btn btn-primary btn-sm" onClick={() => startExam(exam)}>Realizar Examen</button>}
                {canEdit && <button className="btn btn-sm" onClick={() => setShowAddQ(exam.id)}>+ Pregunta</button>}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Create Exam Modal */}
      {showCreate && (
        <div className="modal-overlay" onClick={() => setShowCreate(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header"><h2>Nuevo Examen</h2><button className="modal-close" onClick={() => setShowCreate(false)}>×</button></div>
            <form onSubmit={handleCreateExam} className="flex flex-col gap-4">
              <div className="form-group"><label className="form-label">Título *</label><input className="input" value={examForm.title} onChange={e => setExamForm({...examForm, title: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Curso asociado *</label><select className="select" value={examForm.course_id} onChange={e => setExamForm({...examForm, course_id: e.target.value})} required><option value="">Seleccionar...</option>{courses.map(c => <option key={c.id} value={c.id}>{c.title}</option>)}</select></div>
              <div className="form-group"><label className="form-label">Nota mínima (%)</label><input type="number" className="input" min="0" max="100" value={examForm.passing_score} onChange={e => setExamForm({...examForm, passing_score: e.target.value})} /></div>
              <div className="flex gap-3 justify-between"><button type="button" className="btn" onClick={() => setShowCreate(false)}>Cancelar</button><button type="submit" className="btn btn-primary">Crear Examen</button></div>
            </form>
          </div>
        </div>
      )}

      {/* Add Question Modal */}
      {showAddQ && (
        <div className="modal-overlay" onClick={() => setShowAddQ(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()} style={{ maxWidth: 600 }}>
            <div className="modal-header"><h2>Nueva Pregunta</h2><button className="modal-close" onClick={() => setShowAddQ(null)}>×</button></div>
            <form onSubmit={handleAddQuestion} className="flex flex-col gap-4">
              <div className="form-group"><label className="form-label">Pregunta *</label><textarea className="textarea" value={qForm.question_text} onChange={e => setQForm({...qForm, question_text: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Opción A *</label><input className="input" value={qForm.option_a} onChange={e => setQForm({...qForm, option_a: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Opción B *</label><input className="input" value={qForm.option_b} onChange={e => setQForm({...qForm, option_b: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Opción C *</label><input className="input" value={qForm.option_c} onChange={e => setQForm({...qForm, option_c: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Opción D *</label><input className="input" value={qForm.option_d} onChange={e => setQForm({...qForm, option_d: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Respuesta correcta *</label><select className="select" value={qForm.correct_option} onChange={e => setQForm({...qForm, correct_option: e.target.value})}><option value="a">A</option><option value="b">B</option><option value="c">C</option><option value="d">D</option></select></div>
              <div className="flex gap-3 justify-between"><button type="button" className="btn" onClick={() => setShowAddQ(null)}>Cancelar</button><button type="submit" className="btn btn-primary">Añadir Pregunta</button></div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
