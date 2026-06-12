import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/client';

export default function MaintenancePage() {
  const { user } = useAuth();
  const [machines, setMachines] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedMachine, setSelectedMachine] = useState(null);
  const [maintenances, setMaintenances] = useState([]);
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({ title: '', description: '', frequency: 'unico', next_due: '' });
  const [showLog, setShowLog] = useState(null);
  const [logNote, setLogNote] = useState('');
  const canEdit = ['admin', 'direccion', 'tecnico'].includes(user?.role);

  useEffect(() => { loadMachines(); }, []);

  const loadMachines = async () => {
    try { const res = await api.get('/machines'); setMachines(res.data); }
    catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  const selectMachine = async (machine) => {
    setSelectedMachine(machine);
    try {
      const res = await api.get(`/machines/${machine.id}/maintenance`);
      setMaintenances(res.data);
    } catch (err) { setMaintenances([]); }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await api.post(`/machines/${selectedMachine.id}/maintenance`, { ...form, next_due: form.next_due || null });
      setShowCreate(false);
      selectMachine(selectedMachine);
    } catch (err) { console.error(err); }
  };

  const handleLog = async (e) => {
    e.preventDefault();
    try {
      await api.post(`/maintenance/${showLog}/log`, { notes: logNote });
      setShowLog(null);
      setLogNote('');
      selectMachine(selectedMachine);
    } catch (err) { console.error(err); }
  };

  const getStatusColor = (m) => {
    if (!m.next_due) return 'var(--text-secondary)';
    const due = new Date(m.next_due);
    const now = new Date();
    const diff = (due - now) / (1000 * 60 * 60 * 24);
    if (diff < 0) return 'var(--priority-urgente)';
    if (diff < 7) return 'var(--priority-alta)';
    return 'var(--status-activo)';
  };

  return (
    <div className="animate-fade-in" style={{ maxWidth: 1200 }}>
      <h1 style={{ fontSize: 'var(--font-2xl)', fontWeight: 800, marginBottom: 'var(--space-6)' }}>Mantenimientos</h1>

      <div style={{ display: 'flex', gap: 'var(--space-6)', flexWrap: 'wrap' }}>
        {/* Machine selector */}
        <div style={{ flex: '0 0 280px' }}>
          <h3 style={{ fontSize: 'var(--font-base)', fontWeight: 600, marginBottom: 'var(--space-3)' }}>Selecciona Máquina</h3>
          {loading ? (
            <div className="flex flex-col gap-2">{[1,2].map(i => <div key={i} className="skeleton" style={{ height: 60, borderRadius: 10 }} />)}</div>
          ) : machines.length === 0 ? (
            <p className="text-secondary text-sm">No hay máquinas</p>
          ) : (
            <div className="flex flex-col gap-2">
              {machines.map(m => (
                <button key={m.id} onClick={() => selectMachine(m)} className="btn" style={{ justifyContent: 'flex-start', background: selectedMachine?.id === m.id ? 'rgba(38, 166, 210, 0.1)' : 'var(--surface-glass)', borderColor: selectedMachine?.id === m.id ? 'var(--accent-primary)' : 'var(--border-subtle)', textAlign: 'left' }}>
                  ⚙️ {m.name}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Maintenance list */}
        <div style={{ flex: 1, minWidth: 0 }}>
          {!selectedMachine ? (
            <div className="empty-state"><div className="empty-state-icon">🔧</div><p className="empty-state-text">Selecciona una máquina para ver sus mantenimientos</p></div>
          ) : (
            <>
              <div className="flex items-center justify-between mb-4">
                <h3 style={{ fontSize: 'var(--font-base)', fontWeight: 600 }}>Mantenimientos de {selectedMachine.name}</h3>
                {canEdit && <button className="btn btn-primary btn-sm" onClick={() => { setForm({ title: '', description: '', frequency: 'unico', next_due: '' }); setShowCreate(true); }}>+ Nuevo</button>}
              </div>

              {maintenances.length === 0 ? (
                <p className="text-secondary text-sm">No hay mantenimientos programados</p>
              ) : (
                <div className="flex flex-col gap-3">
                  {maintenances.map(m => (
                    <div key={m.id} className="card" style={{ borderLeft: `3px solid ${getStatusColor(m)}` }}>
                      <div className="flex items-center justify-between mb-2">
                        <h4 style={{ fontWeight: 600 }}>{m.title}</h4>
                        <span className="badge" style={{ background: 'var(--surface-glass)', border: '1px solid var(--border-subtle)' }}>🔄 {m.frequency}</span>
                      </div>
                      {m.description && <p className="text-secondary text-sm mb-2">{m.description}</p>}
                      {m.next_due && <p className="text-sm" style={{ color: getStatusColor(m) }}>📅 Próximo: {new Date(m.next_due).toLocaleDateString('es-ES')}</p>}
                      <div className="flex items-center justify-between mt-3">
                        <span className="text-secondary text-sm">📋 {m.logs?.length || 0} registro{(m.logs?.length || 0) !== 1 ? 's' : ''}</span>
                        {canEdit && <button className="btn btn-sm" onClick={() => setShowLog(m.id)}>✅ Registrar</button>}
                      </div>
                      {m.logs?.length > 0 && (
                        <div className="flex flex-col gap-1 mt-3" style={{ paddingLeft: 'var(--space-3)', borderLeft: '2px solid var(--border-subtle)' }}>
                          {m.logs.slice(0, 3).map(log => (
                            <div key={log.id} className="text-sm text-secondary">
                              {new Date(log.performed_at).toLocaleDateString('es-ES')} — {log.performed_by_user?.full_name || 'Usuario'}: {log.notes || 'Sin notas'}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {/* Create Maintenance Modal */}
      {showCreate && (
        <div className="modal-overlay" onClick={() => setShowCreate(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header"><h2>Nuevo Mantenimiento</h2><button className="modal-close" onClick={() => setShowCreate(false)}>×</button></div>
            <form onSubmit={handleCreate} className="flex flex-col gap-4">
              <div className="form-group"><label className="form-label">Título *</label><input className="input" value={form.title} onChange={e => setForm({...form, title: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Descripción</label><textarea className="textarea" value={form.description} onChange={e => setForm({...form, description: e.target.value})} /></div>
              <div className="form-group"><label className="form-label">Frecuencia</label><select className="select" value={form.frequency} onChange={e => setForm({...form, frequency: e.target.value})}><option value="unico">Único</option><option value="diario">Diario</option><option value="semanal">Semanal</option><option value="mensual">Mensual</option><option value="trimestral">Trimestral</option><option value="anual">Anual</option></select></div>
              <div className="form-group"><label className="form-label">Próxima fecha</label><input type="date" className="input" value={form.next_due} onChange={e => setForm({...form, next_due: e.target.value})} /></div>
              <div className="flex gap-3 justify-between"><button type="button" className="btn" onClick={() => setShowCreate(false)}>Cancelar</button><button type="submit" className="btn btn-primary">Crear</button></div>
            </form>
          </div>
        </div>
      )}

      {/* Log Maintenance Modal */}
      {showLog && (
        <div className="modal-overlay" onClick={() => setShowLog(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()} style={{ maxWidth: 450 }}>
            <div className="modal-header"><h2>Registrar Mantenimiento</h2><button className="modal-close" onClick={() => setShowLog(null)}>×</button></div>
            <form onSubmit={handleLog} className="flex flex-col gap-4">
              <div className="form-group"><label className="form-label">Notas</label><textarea className="textarea" value={logNote} onChange={e => setLogNote(e.target.value)} placeholder="Descripción del trabajo realizado..." /></div>
              <div className="flex gap-3 justify-between"><button type="button" className="btn" onClick={() => setShowLog(null)}>Cancelar</button><button type="submit" className="btn btn-primary">Registrar</button></div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
