import { useState, useEffect } from 'react';
import api from '../api/client';
import { useAuth } from '../context/AuthContext';
import { useToast } from './Toast';
import FileUploader, { FileList } from './FileUploader';
import './TaskModal.css';

const PRIORITY_LABELS = { urgente: '🔴 Urgente', alta: '🟠 Alta', media: '🟡 Media', baja: '🟢 Baja' };

export default function TaskModal({ task, onClose, onUpdate, projectId }) {
  const { user } = useAuth();
  const toast = useToast();
  const [comments, setComments] = useState([]);
  const [files, setFiles] = useState([]);
  const [newComment, setNewComment] = useState('');
  const [editing, setEditing] = useState(false);
  const [editForm, setEditForm] = useState({ title: '', description: '', priority: '' });
  const [technicians, setTechnicians] = useState([]);
  const [availableTechs, setAvailableTechs] = useState([]);
  const [showAssign, setShowAssign] = useState(false);
  const [loadingComments, setLoadingComments] = useState(true);

  const canEdit = ['admin', 'direccion', 'tecnico'].includes(user?.role);
  const canDelete = ['admin', 'direccion'].includes(user?.role);

  useEffect(() => {
    if (task) {
      loadComments();
      loadFiles();
      setEditForm({ title: task.title, description: task.description || '', priority: task.priority });
      setTechnicians(task.technicians || []);
    }
  }, [task]);

  const loadComments = async () => {
    try {
      const res = await api.get(`/tasks/${task.id}/comments`);
      setComments(res.data);
    } catch (err) { console.error(err); }
    finally { setLoadingComments(false); }
  };

  const loadFiles = async () => {
    try {
      const res = await api.get(`/tasks/${task.id}/files`);
      setFiles(res.data);
    } catch (err) { setFiles([]); }
  };

  const handleComment = async (e) => {
    e.preventDefault();
    if (!newComment.trim()) return;
    try {
      await api.post(`/tasks/${task.id}/comments`, { content: newComment });
      setNewComment('');
      loadComments();
      toast.success('Comentario añadido');
    } catch (err) { toast.error('Error al comentar'); }
  };

  const handleSaveEdit = async () => {
    try {
      await api.put(`/tasks/${task.id}`, editForm);
      setEditing(false);
      toast.success('Tarea actualizada');
      if (onUpdate) onUpdate();
    } catch (err) { toast.error('Error al actualizar'); }
  };

  const handleDelete = async () => {
    if (!window.confirm('¿Eliminar esta tarea?')) return;
    try {
      await api.delete(`/tasks/${task.id}`);
      toast.success('Tarea eliminada');
      onClose();
      if (onUpdate) onUpdate();
    } catch (err) { toast.error('Error al eliminar'); }
  };

  const handleAssign = async () => {
    try {
      const res = await api.get('/users?role=tecnico');
      setAvailableTechs(res.data);
    } catch {
      try {
        const res = await api.get('/users');
        setAvailableTechs(res.data.filter(u => u.role === 'tecnico'));
      } catch { setAvailableTechs([]); }
    }
    setShowAssign(true);
  };

  const toggleTechnician = async (tech) => {
    const current = technicians.map(t => t.id);
    const newIds = current.includes(tech.id)
      ? current.filter(id => id !== tech.id)
      : [...current, tech.id];
    try {
      await api.put(`/tasks/${task.id}`, { technician_ids: newIds });
      const updatedTask = await api.get(`/tasks/${task.id}`);
      setTechnicians(updatedTask.data?.technicians || []);
      toast.success('Técnicos actualizados');
      if (onUpdate) onUpdate();
    } catch (err) { toast.error('Error al asignar'); }
  };

  if (!task) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content task-modal" onClick={e => e.stopPropagation()}>
        {/* Header */}
        <div className="modal-header">
          <div className="flex items-center gap-3">
            <span className={`badge badge-priority-${task.priority}`}>{task.priority}</span>
            <span className="text-secondary text-sm">en {task.column}</span>
          </div>
          <div className="flex items-center gap-2">
            {canDelete && (
              <button className="btn btn-sm btn-danger" onClick={handleDelete}>🗑️ Eliminar</button>
            )}
            <button className="modal-close" onClick={onClose}>×</button>
          </div>
        </div>

        {/* Title & Description */}
        {editing ? (
          <div className="flex flex-col gap-3 mb-4">
            <input className="input" value={editForm.title} onChange={e => setEditForm({...editForm, title: e.target.value})} />
            <textarea className="textarea" value={editForm.description} onChange={e => setEditForm({...editForm, description: e.target.value})} />
            <select className="select" value={editForm.priority} onChange={e => setEditForm({...editForm, priority: e.target.value})}>
              {Object.entries(PRIORITY_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
            <div className="flex gap-2">
              <button className="btn btn-primary btn-sm" onClick={handleSaveEdit}>Guardar</button>
              <button className="btn btn-sm" onClick={() => setEditing(false)}>Cancelar</button>
            </div>
          </div>
        ) : (
          <div className="mb-4">
            <div className="flex items-center justify-between">
              <h2 style={{ fontSize: 'var(--font-xl)', fontWeight: 700 }}>{task.title}</h2>
              {canEdit && <button className="btn btn-sm" onClick={() => setEditing(true)}>✏️ Editar</button>}
            </div>
            {task.description && <p className="text-secondary mt-2" style={{ lineHeight: 1.6 }}>{task.description}</p>}
          </div>
        )}

        <div className="task-modal-grid">
          {/* Left: Comments */}
          <div className="task-modal-main">
            <h3 className="task-modal-section-title">💬 Comentarios ({comments.length})</h3>

            <div className="task-comments">
              {loadingComments ? (
                <div className="skeleton" style={{ height: 60, borderRadius: 8 }} />
              ) : comments.length === 0 ? (
                <p className="text-secondary text-sm">Sin comentarios todavía</p>
              ) : (
                comments.map(c => (
                  <div key={c.id} className="comment-item">
                    <div className="comment-avatar">{c.author?.full_name?.charAt(0) || '?'}</div>
                    <div className="comment-body">
                      <div className="comment-meta">
                        <strong>{c.author?.full_name || 'Usuario'}</strong>
                        <span className="text-secondary text-sm">
                          {new Date(c.created_at).toLocaleString('es-ES', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' })}
                        </span>
                      </div>
                      <p className="comment-text">{c.content}</p>
                    </div>
                  </div>
                ))
              )}
            </div>

            <form onSubmit={handleComment} className="comment-form">
              <input
                className="input"
                placeholder="Escribe un comentario..."
                value={newComment}
                onChange={e => setNewComment(e.target.value)}
              />
              <button type="submit" className="btn btn-primary btn-sm" disabled={!newComment.trim()}>Enviar</button>
            </form>
          </div>

          {/* Right: Sidebar */}
          <div className="task-modal-sidebar">
            {/* Technicians */}
            <div className="task-modal-section">
              <div className="flex items-center justify-between">
                <h4 className="task-modal-section-title">🔧 Técnicos</h4>
                {canEdit && <button className="btn btn-sm" onClick={handleAssign}>+ Asignar</button>}
              </div>
              {technicians.length === 0 ? (
                <p className="text-secondary text-sm">Sin asignar</p>
              ) : (
                <div className="flex flex-col gap-1">
                  {technicians.map(t => (
                    <div key={t.id} className="task-tech-item">
                      <span className="task-tech-avatar">{t.full_name?.charAt(0)}</span>
                      <span className="text-sm">{t.full_name}</span>
                    </div>
                  ))}
                </div>
              )}

              {showAssign && (
                <div className="task-assign-list mt-2">
                  {availableTechs.map(tech => (
                    <label key={tech.id} className="task-assign-option">
                      <input
                        type="checkbox"
                        checked={technicians.some(t => t.id === tech.id)}
                        onChange={() => toggleTechnician(tech)}
                        style={{ accentColor: 'var(--accent-primary)' }}
                      />
                      <span>{tech.full_name}</span>
                    </label>
                  ))}
                  <button className="btn btn-sm mt-2 w-full" onClick={() => setShowAssign(false)}>Cerrar</button>
                </div>
              )}
            </div>

            {/* Files */}
            <div className="task-modal-section">
              <h4 className="task-modal-section-title">📎 Archivos</h4>
              <FileList files={files} canDelete={canEdit} onDelete={async (id) => {
                try { await api.delete(`/files/${id}`); loadFiles(); toast.success('Archivo eliminado'); }
                catch { toast.error('Error al eliminar'); }
              }} />
              {canEdit && <FileUploader taskId={task.id} onUpload={loadFiles} />}
            </div>

            {/* Info */}
            <div className="task-modal-section">
              <h4 className="task-modal-section-title">ℹ️ Información</h4>
              <div className="task-info-grid">
                <span className="text-secondary text-sm">Creada</span>
                <span className="text-sm">{new Date(task.created_at).toLocaleDateString('es-ES')}</span>
                <span className="text-secondary text-sm">Prioridad</span>
                <span className="text-sm">{PRIORITY_LABELS[task.priority]}</span>
                <span className="text-secondary text-sm">Columna</span>
                <span className="text-sm">{task.column}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
