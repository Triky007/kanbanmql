import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../api/client';
import KanbanBoard from '../components/KanbanBoard';
import './ProjectPage.css';

export default function ProjectPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const [project, setProject] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const canEdit = ['admin', 'direccion', 'tecnico'].includes(user?.role);

  useEffect(() => { loadProject(); }, [id]);

  const loadProject = async () => {
    try {
      const [projRes, tasksRes] = await Promise.all([
        api.get(`/projects/${id}`),
        api.get(`/projects/${id}/tasks`),
      ]);
      setProject(projRes.data);
      setTasks(tasksRes.data);
    } catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  const handleMoveTask = async (taskId, newColumn, newPosition) => {
    // Optimistic update
    setTasks(prev => prev.map(t => t.id === taskId ? { ...t, column: newColumn, position: newPosition } : t));
    try {
      await api.put(`/tasks/${taskId}/move`, { column: newColumn, position: newPosition });
    } catch (err) {
      loadProject(); // Rollback
    }
  };

  const handleCreateTask = async (taskData) => {
    try {
      await api.post(`/projects/${id}/tasks`, taskData);
      const res = await api.get(`/projects/${id}/tasks`);
      setTasks(res.data);
    } catch (err) { console.error(err); }
  };

  if (loading) {
    return <div className="skeleton" style={{ height: 400, borderRadius: 14 }} />;
  }

  if (!project) {
    return <div className="empty-state"><p>Proyecto no encontrado</p></div>;
  }

  return (
    <div className="project-page animate-fade-in">
      {/* Header */}
      <div className="project-header">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <Link to="/projects" style={{ color: 'var(--text-secondary)', fontSize: 'var(--font-sm)' }}>← Proyectos</Link>
            <span className={`badge badge-status-${project.status}`}>{project.status}</span>
          </div>
          <h1 className="page-title">{project.name}</h1>
          {project.description && <p className="text-secondary" style={{ maxWidth: 600 }}>{project.description}</p>}
        </div>
        <div className="project-meta">
          {project.location && <div className="meta-item">📍 {project.location}</div>}
          {project.client && <div className="meta-item">👤 {project.client.full_name}</div>}
          {project.technicians?.length > 0 && (
            <div className="meta-item">
              🔧 {project.technicians.map(t => t.full_name).join(', ')}
            </div>
          )}
        </div>
      </div>

      {/* Kanban Board */}
      <KanbanBoard
        tasks={tasks}
        onMoveTask={handleMoveTask}
        onCreateTask={handleCreateTask}
        onRefresh={loadProject}
        canEdit={canEdit}
        projectId={id}
      />
    </div>
  );
}
