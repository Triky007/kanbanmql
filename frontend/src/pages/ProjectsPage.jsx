import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../components/Toast';
import api from '../api/client';

export default function ProjectsPage() {
  const { user } = useAuth();
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ name: '', description: '', location: '', machine_type: '', client_id: '' });
  const [clients, setClients] = useState([]);

  const canCreate = ['admin', 'direccion'].includes(user?.role);
  const canDelete = user?.role === 'admin';
  const toast = useToast();

  useEffect(() => { loadProjects(); }, []);

  const loadProjects = async () => {
    try {
      const res = await api.get('/projects');
      setProjects(res.data);
    } catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  const openCreate = async () => {
    setForm({ name: '', description: '', location: '', machine_type: '', client_id: '' });
    if (canCreate) {
      try {
        const res = await api.get('/users/by-role/cliente');
        setClients(res.data);
      } catch (e) {
        try {
          const res = await api.get('/users?role=cliente');
          setClients(res.data);
        } catch (e2) { setClients([]); }
      }
    }
    setShowModal(true);
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await api.post('/projects', {
        ...form,
        client_id: form.client_id ? parseInt(form.client_id) : null,
      });
      setShowModal(false);
      loadProjects();
      toast.success('Proyecto creado correctamente');
    } catch (err) { toast.error('Error al crear proyecto'); }
  };

  const handleDelete = async (e, projectId) => {
    e.preventDefault();
    e.stopPropagation();
    if (!window.confirm('¿Eliminar este proyecto y todas sus tareas?')) return;
    try {
      await api.delete(`/projects/${projectId}`);
      loadProjects();
      toast.success('Proyecto eliminado');
    } catch (err) { toast.error('Error al eliminar proyecto'); }
  };

  return (
    <div className="animate-fade-in" style={{ maxWidth: 1200 }}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="page-title" style={{ fontSize: 'var(--font-2xl)', fontWeight: 800 }}>Proyectos</h1>
          <p className="text-secondary text-sm">{projects.length} proyecto{projects.length !== 1 ? 's' : ''}</p>
        </div>
        {canCreate && (
          <button className="btn btn-primary" onClick={openCreate}>+ Nuevo Proyecto</button>
        )}
      </div>

      {loading ? (
        <div className="stats-grid">{[1,2,3].map(i => <div key={i} className="skeleton" style={{height:140,borderRadius:14}}/>)}</div>
      ) : projects.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">📁</div>
          <p className="empty-state-text">No hay proyectos</p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: 'var(--space-4)' }}>
          {projects.map((project, i) => (
            <Link to={`/projects/${project.id}`} key={project.id} className="project-quick-card animate-slide-up" style={{ animationDelay: `${i * 50}ms`, textDecoration: 'none', color: 'inherit' }}>
              <div className="flex items-center justify-between mb-2">
                <span className={`badge badge-status-${project.status}`}>{project.status}</span>
                <div className="flex items-center gap-2">
                {canDelete && (
                  <button className="btn btn-sm btn-danger" style={{padding:'2px 6px',fontSize:11}} onClick={(e) => handleDelete(e, project.id)} title="Eliminar">🗑️</button>
                )}
                <span style={{fontSize:'var(--font-xs)',color:'var(--text-secondary)'}}>{project.completed_count}/{project.task_count} tareas</span>
                </div>
              </div>
              <h3 style={{fontSize:'var(--font-md)',fontWeight:600,marginBottom:'var(--space-1)'}}>{project.name}</h3>
              {project.location && <p className="text-secondary text-sm">📍 {project.location}</p>}
              {project.client && <p className="text-secondary text-sm" style={{marginTop:4}}>👤 {project.client.full_name}</p>}
              {project.technicians?.length > 0 && (
                <div className="flex gap-1" style={{marginTop:8}}>
                  {project.technicians.map(t => (
                    <span key={t.id} title={t.full_name} style={{width:28,height:28,borderRadius:'50%',background:'var(--accent-gradient)',display:'flex',alignItems:'center',justifyContent:'center',fontSize:'var(--font-xs)',fontWeight:600,color:'white'}}>
                      {t.full_name.charAt(0)}
                    </span>
                  ))}
                </div>
              )}
              {project.task_count > 0 && (
                <div className="progress-bar mt-2">
                  <div className="progress-fill" style={{width:`${(project.completed_count/project.task_count*100)}%`}}/>
                </div>
              )}
            </Link>
          ))}
        </div>
      )}

      {/* Create Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h2>Nuevo Proyecto</h2>
              <button className="modal-close" onClick={() => setShowModal(false)}>×</button>
            </div>
            <form onSubmit={handleCreate} className="flex flex-col gap-4">
              <div className="form-group">
                <label className="form-label">Nombre *</label>
                <input className="input" value={form.name} onChange={e => setForm({...form, name: e.target.value})} required />
              </div>
              <div className="form-group">
                <label className="form-label">Descripción</label>
                <textarea className="textarea" value={form.description} onChange={e => setForm({...form, description: e.target.value})} />
              </div>
              <div className="form-group">
                <label className="form-label">Ubicación</label>
                <input className="input" value={form.location} onChange={e => setForm({...form, location: e.target.value})} />
              </div>
              <div className="form-group">
                <label className="form-label">Tipo de maquinaria</label>
                <input className="input" value={form.machine_type} onChange={e => setForm({...form, machine_type: e.target.value})} />
              </div>
              <div className="form-group">
                <label className="form-label">Cliente</label>
                <select className="select" value={form.client_id} onChange={e => setForm({...form, client_id: e.target.value})}>
                  <option value="">Sin asignar</option>
                  {clients.map(c => <option key={c.id} value={c.id}>{c.full_name}</option>)}
                </select>
              </div>
              <div className="flex gap-3 justify-between" style={{marginTop:'var(--space-2)'}}>
                <button type="button" className="btn" onClick={() => setShowModal(false)}>Cancelar</button>
                <button type="submit" className="btn btn-primary">Crear Proyecto</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
