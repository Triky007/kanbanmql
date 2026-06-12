import { useState } from 'react';
import TaskModal from './TaskModal';
import { useToast } from './Toast';
import './KanbanBoard.css';

const COLUMNS = [
  { key: 'pendiente', label: 'Pendiente', color: 'var(--col-pendiente)', icon: '⏳' },
  { key: 'preparacion', label: 'En Preparación', color: 'var(--col-preparacion)', icon: '📋' },
  { key: 'instalacion', label: 'En Instalación', color: 'var(--col-instalacion)', icon: '🔧' },
  { key: 'pruebas', label: 'En Pruebas', color: 'var(--col-pruebas)', icon: '🧪' },
  { key: 'completado', label: 'Completado', color: 'var(--col-completado)', icon: '✅' },
];

const PRIORITY_COLORS = {
  urgente: 'var(--priority-urgente)',
  alta: 'var(--priority-alta)',
  media: 'var(--priority-media)',
  baja: 'var(--priority-baja)',
};

export default function KanbanBoard({ tasks, onMoveTask, onCreateTask, onRefresh, canEdit, projectId }) {
  const [draggedTask, setDraggedTask] = useState(null);
  const [dragOverColumn, setDragOverColumn] = useState(null);
  const [showCreateModal, setShowCreateModal] = useState(null);
  const [selectedTask, setSelectedTask] = useState(null);
  const [newTask, setNewTask] = useState({ title: '', description: '', priority: 'media' });
  const toast = useToast();

  const getColumnTasks = (columnKey) =>
    tasks.filter(t => t.column === columnKey).sort((a, b) => a.position - b.position);

  const handleDragStart = (e, task) => {
    if (!canEdit) return;
    setDraggedTask(task);
    e.dataTransfer.effectAllowed = 'move';
    e.target.classList.add('task-dragging');
  };

  const handleDragEnd = (e) => {
    e.target.classList.remove('task-dragging');
    setDraggedTask(null);
    setDragOverColumn(null);
  };

  const handleDragOver = (e, columnKey) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
    setDragOverColumn(columnKey);
  };

  const handleDrop = (e, columnKey) => {
    e.preventDefault();
    setDragOverColumn(null);
    if (draggedTask && draggedTask.column !== columnKey) {
      const targetTasks = getColumnTasks(columnKey);
      onMoveTask(draggedTask.id, columnKey, targetTasks.length);
      toast.success(`Tarea movida a ${COLUMNS.find(c => c.key === columnKey)?.label}`);
    }
  };

  const handleCreateSubmit = (e) => {
    e.preventDefault();
    onCreateTask({ ...newTask, column: showCreateModal });
    setShowCreateModal(null);
    setNewTask({ title: '', description: '', priority: 'media' });
    toast.success('Tarea creada');
  };

  const handleTaskClick = (task, e) => {
    // Don't open modal if dragging
    if (e.defaultPrevented) return;
    setSelectedTask(task);
  };

  return (
    <>
      <div className="kanban-board">
        {COLUMNS.map(col => {
          const colTasks = getColumnTasks(col.key);
          return (
            <div
              key={col.key}
              className={`kanban-column ${dragOverColumn === col.key ? 'kanban-column-dragover' : ''}`}
              onDragOver={(e) => handleDragOver(e, col.key)}
              onDragLeave={() => setDragOverColumn(null)}
              onDrop={(e) => handleDrop(e, col.key)}
            >
              <div className="kanban-column-header">
                <div className="kanban-column-title">
                  <span className="kanban-column-dot" style={{ background: col.color }} />
                  <span>{col.icon} {col.label}</span>
                </div>
                <span className="kanban-column-count">{colTasks.length}</span>
              </div>

              <div className="kanban-column-body">
                {colTasks.map(task => (
                  <div
                    key={task.id}
                    className="kanban-task"
                    draggable={canEdit}
                    onDragStart={(e) => handleDragStart(e, task)}
                    onDragEnd={handleDragEnd}
                    onClick={(e) => handleTaskClick(task, e)}
                    style={{ borderLeftColor: PRIORITY_COLORS[task.priority] }}
                  >
                    <div className="kanban-task-header">
                      <span className={`badge badge-priority-${task.priority}`}>{task.priority}</span>
                      <div className="flex gap-2">
                        {task.file_count > 0 && (
                          <span className="kanban-task-meta">📎 {task.file_count}</span>
                        )}
                        {task.comment_count > 0 && (
                          <span className="kanban-task-meta">💬 {task.comment_count}</span>
                        )}
                      </div>
                    </div>
                    <h4 className="kanban-task-title">{task.title}</h4>
                    {task.description && (
                      <p className="kanban-task-desc">{task.description.substring(0, 80)}{task.description.length > 80 ? '...' : ''}</p>
                    )}
                    {task.technicians?.length > 0 && (
                      <div className="kanban-task-assignees">
                        {task.technicians.map(t => (
                          <span key={t.id} className="kanban-task-avatar" title={t.full_name}>
                            {t.full_name.charAt(0)}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                ))}

                {canEdit && (
                  <button
                    className="kanban-add-task"
                    onClick={() => setShowCreateModal(col.key)}
                  >
                    + Añadir tarea
                  </button>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Task Detail Modal */}
      {selectedTask && (
        <TaskModal
          task={selectedTask}
          projectId={projectId}
          onClose={() => setSelectedTask(null)}
          onUpdate={() => { setSelectedTask(null); if (onRefresh) onRefresh(); }}
        />
      )}

      {/* Create Task Modal */}
      {showCreateModal && (
        <div className="modal-overlay" onClick={() => setShowCreateModal(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()} style={{ maxWidth: 450 }}>
            <div className="modal-header">
              <h2>Nueva Tarea</h2>
              <button className="modal-close" onClick={() => setShowCreateModal(null)}>×</button>
            </div>
            <form onSubmit={handleCreateSubmit} className="flex flex-col gap-4">
              <div className="form-group">
                <label className="form-label">Título *</label>
                <input className="input" value={newTask.title} onChange={e => setNewTask({...newTask, title: e.target.value})} required autoFocus />
              </div>
              <div className="form-group">
                <label className="form-label">Descripción</label>
                <textarea className="textarea" value={newTask.description} onChange={e => setNewTask({...newTask, description: e.target.value})} />
              </div>
              <div className="form-group">
                <label className="form-label">Prioridad</label>
                <select className="select" value={newTask.priority} onChange={e => setNewTask({...newTask, priority: e.target.value})}>
                  <option value="baja">Baja</option>
                  <option value="media">Media</option>
                  <option value="alta">Alta</option>
                  <option value="urgente">Urgente</option>
                </select>
              </div>
              <div className="flex gap-3 justify-between">
                <button type="button" className="btn" onClick={() => setShowCreateModal(null)}>Cancelar</button>
                <button type="submit" className="btn btn-primary">Crear Tarea</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
