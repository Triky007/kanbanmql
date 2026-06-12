import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Link } from 'react-router-dom';
import api from '../api/client';
import './DashboardPage.css';

export default function DashboardPage() {
  const { user } = useAuth();
  const [stats, setStats] = useState({ projects: [], courses: [], exams: [] });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [projectsRes, coursesRes, examsRes] = await Promise.all([
        api.get('/projects'),
        api.get('/courses'),
        api.get('/exams'),
      ]);
      setStats({
        projects: projectsRes.data,
        courses: coursesRes.data,
        exams: examsRes.data,
      });
    } catch (err) {
      console.error('Error loading dashboard:', err);
    } finally {
      setLoading(false);
    }
  };

  const activeProjects = stats.projects.filter(p => p.status === 'activo');
  const totalTasks = stats.projects.reduce((sum, p) => sum + (p.task_count || 0), 0);
  const completedTasks = stats.projects.reduce((sum, p) => sum + (p.completed_count || 0), 0);
  const progressPercent = totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 0;

  if (loading) {
    return (
      <div className="dashboard">
        <h1 className="page-title">Dashboard</h1>
        <div className="stats-grid">
          {[1, 2, 3, 4].map(i => (
            <div key={i} className="stat-card skeleton" style={{ height: 120 }} />
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard animate-fade-in">
      <div className="dashboard-welcome">
        <h1 className="page-title">
          Bienvenido, <span className="text-accent">{user?.full_name?.split(' ')[0]}</span>
        </h1>
        <p className="text-secondary">Panel de control — {new Date().toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })}</p>
      </div>

      {/* Stats Grid */}
      <div className="stats-grid">
        <div className="stat-card stat-projects">
          <div className="stat-icon">📁</div>
          <div className="stat-info">
            <div className="stat-value">{activeProjects.length}</div>
            <div className="stat-label">Proyectos Activos</div>
          </div>
        </div>

        <div className="stat-card stat-tasks">
          <div className="stat-icon">✅</div>
          <div className="stat-info">
            <div className="stat-value">{completedTasks}/{totalTasks}</div>
            <div className="stat-label">Tareas Completadas</div>
            <div className="progress-bar mt-2">
              <div className="progress-fill" style={{ width: `${progressPercent}%` }} />
            </div>
          </div>
        </div>

        <div className="stat-card stat-courses">
          <div className="stat-icon">📚</div>
          <div className="stat-info">
            <div className="stat-value">{stats.courses.length}</div>
            <div className="stat-label">Cursos Disponibles</div>
          </div>
        </div>

        <div className="stat-card stat-exams">
          <div className="stat-icon">📝</div>
          <div className="stat-info">
            <div className="stat-value">{stats.exams.length}</div>
            <div className="stat-label">Exámenes</div>
          </div>
        </div>
      </div>

      {/* Recent Projects */}
      <div className="dashboard-section">
        <div className="section-header">
          <h2>Proyectos Recientes</h2>
          <Link to="/projects" className="btn btn-sm">Ver todos →</Link>
        </div>
        
        {stats.projects.length === 0 ? (
          <div className="empty-state">
            <div className="empty-state-icon">📁</div>
            <p className="empty-state-text">No hay proyectos todavía</p>
            {user?.role === 'admin' || user?.role === 'direccion' ? (
              <Link to="/projects" className="btn btn-primary">Crear Proyecto</Link>
            ) : null}
          </div>
        ) : (
          <div className="projects-quick-grid">
            {stats.projects.slice(0, 6).map((project, i) => (
              <Link
                to={`/projects/${project.id}`}
                key={project.id}
                className="project-quick-card animate-slide-up"
                style={{ animationDelay: `${i * 60}ms` }}
              >
                <div className="project-quick-header">
                  <span className={`badge badge-status-${project.status}`}>{project.status}</span>
                  <span className="project-quick-tasks">{project.completed_count}/{project.task_count}</span>
                </div>
                <h3>{project.name}</h3>
                <p className="text-secondary text-sm">{project.location || 'Sin ubicación'}</p>
                {project.task_count > 0 && (
                  <div className="progress-bar mt-2">
                    <div className="progress-fill" style={{ width: `${project.task_count > 0 ? (project.completed_count / project.task_count * 100) : 0}%` }} />
                  </div>
                )}
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
