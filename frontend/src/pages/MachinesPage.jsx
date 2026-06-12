import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/client';

export default function MachinesPage() {
  const { user } = useAuth();
  const [machines, setMachines] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [selectedMachine, setSelectedMachine] = useState(null);
  const [form, setForm] = useState({ name: '', model: '', serial_number: '', manufacturer: '', description: '' });
  const [partForm, setPartForm] = useState({ name: '', description: '' });
  const [showPartModal, setShowPartModal] = useState(false);
  const canEdit = ['admin', 'direccion'].includes(user?.role);

  useEffect(() => { loadMachines(); }, []);

  const loadMachines = async () => {
    try { const res = await api.get('/machines'); setMachines(res.data); }
    catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try { await api.post('/machines', form); setShowModal(false); loadMachines(); }
    catch (err) { console.error(err); }
  };

  const handleAddPart = async (e) => {
    e.preventDefault();
    try {
      await api.post(`/machines/${selectedMachine.id}/parts`, partForm);
      setShowPartModal(false);
      setPartForm({ name: '', description: '' });
      loadMachines();
      const res = await api.get(`/machines/${selectedMachine.id}`);
      setSelectedMachine(res.data);
    } catch (err) { console.error(err); }
  };

  return (
    <div className="animate-fade-in" style={{ maxWidth: 1200 }}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 style={{ fontSize: 'var(--font-2xl)', fontWeight: 800, marginBottom: 4 }}>Máquinas</h1>
          <p className="text-secondary text-sm">{machines.length} máquina{machines.length !== 1 ? 's' : ''} registrada{machines.length !== 1 ? 's' : ''}</p>
        </div>
        {canEdit && <button className="btn btn-primary" onClick={() => { setForm({ name: '', model: '', serial_number: '', manufacturer: '', description: '' }); setShowModal(true); }}>+ Nueva Máquina</button>}
      </div>

      {loading ? (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: 'var(--space-4)' }}>
          {[1,2,3].map(i => <div key={i} className="skeleton" style={{ height: 200, borderRadius: 14 }} />)}
        </div>
      ) : machines.length === 0 ? (
        <div className="empty-state"><div className="empty-state-icon">⚙️</div><p className="empty-state-text">No hay máquinas registradas</p></div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: 'var(--space-4)' }}>
          {machines.map((machine, i) => (
            <div key={machine.id} className="card animate-slide-up" style={{ animationDelay: `${i * 50}ms`, cursor: 'pointer' }} onClick={() => setSelectedMachine(machine)}>
              <div className="flex items-center gap-3 mb-4">
                <div style={{ width: 48, height: 48, borderRadius: 'var(--radius-md)', background: 'var(--accent-gradient)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1.5rem' }}>⚙️</div>
                <div>
                  <h3 style={{ fontWeight: 600 }}>{machine.name}</h3>
                  <p className="text-secondary text-sm">{machine.model} {machine.serial_number && `· ${machine.serial_number}`}</p>
                </div>
              </div>
              {machine.manufacturer && <p className="text-sm text-secondary mb-2">Fabricante: {machine.manufacturer}</p>}
              <div className="flex gap-3" style={{ marginTop: 'var(--space-3)' }}>
                <span className="badge" style={{ background: 'var(--surface-glass)', border: '1px solid var(--border-subtle)' }}>🔩 {machine.parts?.length || 0} partes</span>
                <span className="badge" style={{ background: 'var(--surface-glass)', border: '1px solid var(--border-subtle)' }}>📚 {machine.course_count || 0} cursos</span>
                <span className="badge" style={{ background: 'var(--surface-glass)', border: '1px solid var(--border-subtle)' }}>🔧 {machine.maintenance_count || 0} mant.</span>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Machine Detail Modal */}
      {selectedMachine && (
        <div className="modal-overlay" onClick={() => setSelectedMachine(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()} style={{ maxWidth: 700 }}>
            <div className="modal-header">
              <h2>⚙️ {selectedMachine.name}</h2>
              <button className="modal-close" onClick={() => setSelectedMachine(null)}>×</button>
            </div>
            <div className="flex flex-col gap-3 mb-4">
              {selectedMachine.model && <p><strong>Modelo:</strong> {selectedMachine.model}</p>}
              {selectedMachine.serial_number && <p><strong>Nº Serie:</strong> {selectedMachine.serial_number}</p>}
              {selectedMachine.manufacturer && <p><strong>Fabricante:</strong> {selectedMachine.manufacturer}</p>}
              {selectedMachine.description && <p className="text-secondary">{selectedMachine.description}</p>}
            </div>
            <div className="flex items-center justify-between mb-3">
              <h3>Partes ({selectedMachine.parts?.length || 0})</h3>
              {canEdit && <button className="btn btn-sm btn-primary" onClick={() => setShowPartModal(true)}>+ Añadir Parte</button>}
            </div>
            {selectedMachine.parts?.length > 0 ? (
              <div className="flex flex-col gap-2">
                {selectedMachine.parts.map(part => (
                  <div key={part.id} style={{ background: 'var(--surface-glass)', padding: 'var(--space-3)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
                    <div className="flex items-center justify-between">
                      <strong style={{ fontSize: 'var(--font-sm)' }}>{part.name}</strong>
                      <div className="flex gap-2">
                        <span className="text-sm text-secondary">📚 {part.course_count}</span>
                        <span className="text-sm text-secondary">📎 {part.file_count}</span>
                      </div>
                    </div>
                    {part.description && <p className="text-sm text-secondary mt-2">{part.description}</p>}
                  </div>
                ))}
              </div>
            ) : <p className="text-secondary text-sm">No hay partes registradas</p>}
          </div>
        </div>
      )}

      {/* Create Machine Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header"><h2>Nueva Máquina</h2><button className="modal-close" onClick={() => setShowModal(false)}>×</button></div>
            <form onSubmit={handleCreate} className="flex flex-col gap-4">
              <div className="form-group"><label className="form-label">Nombre *</label><input className="input" value={form.name} onChange={e => setForm({...form, name: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Modelo</label><input className="input" value={form.model} onChange={e => setForm({...form, model: e.target.value})} /></div>
              <div className="form-group"><label className="form-label">Nº Serie</label><input className="input" value={form.serial_number} onChange={e => setForm({...form, serial_number: e.target.value})} /></div>
              <div className="form-group"><label className="form-label">Fabricante</label><input className="input" value={form.manufacturer} onChange={e => setForm({...form, manufacturer: e.target.value})} /></div>
              <div className="form-group"><label className="form-label">Descripción</label><textarea className="textarea" value={form.description} onChange={e => setForm({...form, description: e.target.value})} /></div>
              <div className="flex gap-3 justify-between"><button type="button" className="btn" onClick={() => setShowModal(false)}>Cancelar</button><button type="submit" className="btn btn-primary">Crear</button></div>
            </form>
          </div>
        </div>
      )}

      {/* Add Part Modal */}
      {showPartModal && (
        <div className="modal-overlay" onClick={() => setShowPartModal(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()} style={{ maxWidth: 450 }}>
            <div className="modal-header"><h2>Nueva Parte</h2><button className="modal-close" onClick={() => setShowPartModal(false)}>×</button></div>
            <form onSubmit={handleAddPart} className="flex flex-col gap-4">
              <div className="form-group"><label className="form-label">Nombre *</label><input className="input" value={partForm.name} onChange={e => setPartForm({...partForm, name: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Descripción</label><textarea className="textarea" value={partForm.description} onChange={e => setPartForm({...partForm, description: e.target.value})} /></div>
              <div className="flex gap-3 justify-between"><button type="button" className="btn" onClick={() => setShowPartModal(false)}>Cancelar</button><button type="submit" className="btn btn-primary">Añadir Parte</button></div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
