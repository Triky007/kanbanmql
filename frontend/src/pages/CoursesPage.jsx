import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/client';

export default function CoursesPage() {
  const { user } = useAuth();
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [form, setForm] = useState({ title: '', description: '', course_type: 'formacion' });
  const [contentForm, setContentForm] = useState({ title: '', content_text: '' });
  const [showContentModal, setShowContentModal] = useState(false);
  const canEdit = ['admin', 'direccion', 'tecnico'].includes(user?.role);

  useEffect(() => { loadCourses(); }, []);

  const loadCourses = async () => {
    try { const res = await api.get('/courses'); setCourses(res.data); }
    catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try { await api.post('/courses', form); setShowModal(false); loadCourses(); }
    catch (err) { console.error(err); }
  };

  const handleAddContent = async (e) => {
    e.preventDefault();
    try {
      await api.post(`/courses/${selectedCourse.id}/content`, { ...contentForm, position: selectedCourse.contents?.length || 0 });
      setShowContentModal(false);
      setContentForm({ title: '', content_text: '' });
      const res = await api.get(`/courses/${selectedCourse.id}`);
      setSelectedCourse(res.data);
      loadCourses();
    } catch (err) { console.error(err); }
  };

  const viewCourse = async (course) => {
    try { const res = await api.get(`/courses/${course.id}`); setSelectedCourse(res.data); }
    catch (err) { setSelectedCourse(course); }
  };

  return (
    <div className="animate-fade-in" style={{ maxWidth: 1200 }}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 style={{ fontSize: 'var(--font-2xl)', fontWeight: 800, marginBottom: 4 }}>Formaciones y Cursos</h1>
          <p className="text-secondary text-sm">{courses.length} curso{courses.length !== 1 ? 's' : ''} disponible{courses.length !== 1 ? 's' : ''}</p>
        </div>
        {canEdit && <button className="btn btn-primary" onClick={() => { setForm({ title: '', description: '', course_type: 'formacion' }); setShowModal(true); }}>+ Nuevo Curso</button>}
      </div>

      {loading ? (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 'var(--space-4)' }}>
          {[1,2,3].map(i => <div key={i} className="skeleton" style={{ height: 160, borderRadius: 14 }} />)}
        </div>
      ) : courses.length === 0 ? (
        <div className="empty-state"><div className="empty-state-icon">📚</div><p className="empty-state-text">No hay cursos disponibles</p></div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 'var(--space-4)' }}>
          {courses.map((course, i) => (
            <div key={course.id} className="card animate-slide-up" style={{ animationDelay: `${i * 50}ms`, cursor: 'pointer' }} onClick={() => viewCourse(course)}>
              <div className="flex items-center justify-between mb-3">
                <span className="badge" style={{ background: course.course_type === 'formacion' ? 'rgba(38, 166, 210, 0.15)' : 'rgba(130, 80, 220, 0.15)', color: course.course_type === 'formacion' ? 'var(--accent-primary)' : 'var(--role-admin)', border: `1px solid ${course.course_type === 'formacion' ? 'rgba(38, 166, 210, 0.3)' : 'rgba(130, 80, 220, 0.3)'}` }}>
                  {course.course_type === 'formacion' ? '🎓 Formación' : 'ℹ️ Informativo'}
                </span>
                {course.exam_count > 0 && <span className="text-sm text-secondary">📝 {course.exam_count} examen{course.exam_count !== 1 ? 'es' : ''}</span>}
              </div>
              <h3 style={{ fontSize: 'var(--font-md)', fontWeight: 600, marginBottom: 4 }}>{course.title}</h3>
              {course.description && <p className="text-secondary text-sm">{course.description.substring(0, 100)}{course.description.length > 100 ? '...' : ''}</p>}
              <div className="flex gap-2 mt-4">
                <span className="badge" style={{ background: 'var(--surface-glass)', border: '1px solid var(--border-subtle)' }}>📄 {course.contents?.length || 0} secciones</span>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Course Detail Modal */}
      {selectedCourse && (
        <div className="modal-overlay" onClick={() => setSelectedCourse(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()} style={{ maxWidth: 750, maxHeight: '90vh' }}>
            <div className="modal-header">
              <h2>{selectedCourse.course_type === 'formacion' ? '🎓' : 'ℹ️'} {selectedCourse.title}</h2>
              <button className="modal-close" onClick={() => setSelectedCourse(null)}>×</button>
            </div>
            {selectedCourse.description && <p className="text-secondary mb-4">{selectedCourse.description}</p>}
            
            <div className="flex items-center justify-between mb-3">
              <h3>Contenido ({selectedCourse.contents?.length || 0} secciones)</h3>
              {canEdit && <button className="btn btn-sm btn-primary" onClick={() => setShowContentModal(true)}>+ Añadir Sección</button>}
            </div>
            
            {selectedCourse.contents?.length > 0 ? (
              <div className="flex flex-col gap-3">
                {selectedCourse.contents.map((content, idx) => (
                  <div key={content.id} style={{ background: 'var(--surface-glass)', padding: 'var(--space-4)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
                    <h4 style={{ fontSize: 'var(--font-sm)', fontWeight: 600, marginBottom: 'var(--space-2)' }}>
                      {idx + 1}. {content.title}
                    </h4>
                    <p style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)', whiteSpace: 'pre-wrap', lineHeight: 1.6 }}>
                      {content.content_text}
                    </p>
                  </div>
                ))}
              </div>
            ) : <p className="text-secondary text-sm">No hay contenido todavía</p>}
          </div>
        </div>
      )}

      {/* Create Course Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header"><h2>Nuevo Curso</h2><button className="modal-close" onClick={() => setShowModal(false)}>×</button></div>
            <form onSubmit={handleCreate} className="flex flex-col gap-4">
              <div className="form-group"><label className="form-label">Título *</label><input className="input" value={form.title} onChange={e => setForm({...form, title: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Descripción</label><textarea className="textarea" value={form.description} onChange={e => setForm({...form, description: e.target.value})} /></div>
              <div className="form-group"><label className="form-label">Tipo</label><select className="select" value={form.course_type} onChange={e => setForm({...form, course_type: e.target.value})}><option value="formacion">Formación</option><option value="informativo">Informativo</option></select></div>
              <div className="flex gap-3 justify-between"><button type="button" className="btn" onClick={() => setShowModal(false)}>Cancelar</button><button type="submit" className="btn btn-primary">Crear Curso</button></div>
            </form>
          </div>
        </div>
      )}

      {/* Add Content Modal */}
      {showContentModal && (
        <div className="modal-overlay" onClick={() => setShowContentModal(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header"><h2>Nueva Sección</h2><button className="modal-close" onClick={() => setShowContentModal(false)}>×</button></div>
            <form onSubmit={handleAddContent} className="flex flex-col gap-4">
              <div className="form-group"><label className="form-label">Título *</label><input className="input" value={contentForm.title} onChange={e => setContentForm({...contentForm, title: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Contenido</label><textarea className="textarea" value={contentForm.content_text} onChange={e => setContentForm({...contentForm, content_text: e.target.value})} style={{ minHeight: 200 }} /></div>
              <div className="flex gap-3 justify-between"><button type="button" className="btn" onClick={() => setShowContentModal(false)}>Cancelar</button><button type="submit" className="btn btn-primary">Añadir</button></div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
