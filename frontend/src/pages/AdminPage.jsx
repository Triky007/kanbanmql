import { useState, useEffect } from 'react';
import api from '../api/client';

const ROLE_LABELS = { admin: 'Administrador', direccion: 'Dirección', tecnico: 'Técnico', cliente: 'Cliente', operario: 'Operario' };
const ROLES = ['admin', 'direccion', 'tecnico', 'cliente', 'operario'];

export default function AdminPage() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editUser, setEditUser] = useState(null);
  const [form, setForm] = useState({ email: '', full_name: '', password: '', role: 'cliente' });
  const [filterRole, setFilterRole] = useState('');

  useEffect(() => { loadUsers(); }, []);

  const loadUsers = async () => {
    try { const res = await api.get('/users'); setUsers(res.data); }
    catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await api.post('/users', form);
      setShowModal(false);
      loadUsers();
    } catch (err) { alert(err.response?.data?.detail || 'Error'); }
  };

  const handleUpdate = async (e) => {
    e.preventDefault();
    try {
      const data = { ...form };
      if (!data.password) delete data.password;
      await api.put(`/users/${editUser.id}`, data);
      setEditUser(null);
      loadUsers();
    } catch (err) { alert(err.response?.data?.detail || 'Error'); }
  };

  const handleToggleActive = async (user) => {
    try {
      if (user.is_active) {
        await api.delete(`/users/${user.id}`);
      } else {
        await api.put(`/users/${user.id}`, { is_active: true });
      }
      loadUsers();
    } catch (err) { alert(err.response?.data?.detail || 'Error'); }
  };

  const filtered = filterRole ? users.filter(u => u.role === filterRole) : users;

  return (
    <div className="animate-fade-in" style={{ maxWidth: 1200 }}>
      <h1 style={{ fontSize: 'var(--font-2xl)', fontWeight: 800, marginBottom: 'var(--space-6)' }}>🛡️ Administración</h1>

      {/* Stats */}
      <div className="stats-grid" style={{ marginBottom: 'var(--space-6)' }}>
        {ROLES.map(role => {
          const count = users.filter(u => u.role === role).length;
          return (
            <div key={role} className="stat-card" style={{ cursor: 'pointer' }} onClick={() => setFilterRole(filterRole === role ? '' : role)}>
              <div className="stat-info">
                <div className="stat-value">{count}</div>
                <div className="stat-label">{ROLE_LABELS[role]}</div>
              </div>
              <span className={`badge badge-role-${role}`} style={{ alignSelf: 'flex-start' }}>{ROLE_LABELS[role]}</span>
            </div>
          );
        })}
      </div>

      {/* Users Table */}
      <div className="flex items-center justify-between mb-4">
        <h2 style={{ fontSize: 'var(--font-lg)', fontWeight: 700 }}>
          Usuarios {filterRole && <span className="text-secondary text-sm">(filtrado: {ROLE_LABELS[filterRole]})</span>}
          {filterRole && <button className="btn btn-sm" style={{ marginLeft: 8 }} onClick={() => setFilterRole('')}>✕</button>}
        </h2>
        <button className="btn btn-primary" onClick={() => { setForm({ email: '', full_name: '', password: '', role: 'cliente' }); setShowModal(true); }}>+ Nuevo Usuario</button>
      </div>

      {loading ? (
        <div className="skeleton" style={{ height: 300, borderRadius: 14 }} />
      ) : (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Nombre</th>
                <th>Email</th>
                <th>Rol</th>
                <th>Estado</th>
                <th>Fecha</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map(u => (
                <tr key={u.id}>
                  <td style={{ fontWeight: 500 }}>{u.full_name}</td>
                  <td className="text-secondary">{u.email}</td>
                  <td><span className={`badge badge-role-${u.role}`}>{ROLE_LABELS[u.role]}</span></td>
                  <td>
                    <span className={`badge ${u.is_active ? 'badge-status-activo' : 'badge-status-pausado'}`}>
                      {u.is_active ? 'Activo' : 'Inactivo'}
                    </span>
                  </td>
                  <td className="text-secondary text-sm">{new Date(u.created_at).toLocaleDateString('es-ES')}</td>
                  <td>
                    <div className="flex gap-2">
                      <button className="btn btn-sm" onClick={() => { setForm({ email: u.email, full_name: u.full_name, password: '', role: u.role }); setEditUser(u); }}>✏️</button>
                      <button className={`btn btn-sm ${u.is_active ? 'btn-danger' : ''}`} onClick={() => handleToggleActive(u)}>
                        {u.is_active ? '🚫' : '✅'}
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Create Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header"><h2>Nuevo Usuario</h2><button className="modal-close" onClick={() => setShowModal(false)}>×</button></div>
            <form onSubmit={handleCreate} className="flex flex-col gap-4">
              <div className="form-group"><label className="form-label">Nombre completo *</label><input className="input" value={form.full_name} onChange={e => setForm({...form, full_name: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Email *</label><input type="email" className="input" value={form.email} onChange={e => setForm({...form, email: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Contraseña *</label><input type="password" className="input" value={form.password} onChange={e => setForm({...form, password: e.target.value})} required /></div>
              <div className="form-group"><label className="form-label">Rol *</label><select className="select" value={form.role} onChange={e => setForm({...form, role: e.target.value})}>{ROLES.map(r => <option key={r} value={r}>{ROLE_LABELS[r]}</option>)}</select></div>
              <div className="flex gap-3 justify-between"><button type="button" className="btn" onClick={() => setShowModal(false)}>Cancelar</button><button type="submit" className="btn btn-primary">Crear Usuario</button></div>
            </form>
          </div>
        </div>
      )}

      {/* Edit Modal */}
      {editUser && (
        <div className="modal-overlay" onClick={() => setEditUser(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header"><h2>Editar Usuario</h2><button className="modal-close" onClick={() => setEditUser(null)}>×</button></div>
            <form onSubmit={handleUpdate} className="flex flex-col gap-4">
              <div className="form-group"><label className="form-label">Nombre completo</label><input className="input" value={form.full_name} onChange={e => setForm({...form, full_name: e.target.value})} /></div>
              <div className="form-group"><label className="form-label">Email</label><input type="email" className="input" value={form.email} onChange={e => setForm({...form, email: e.target.value})} /></div>
              <div className="form-group"><label className="form-label">Nueva contraseña (dejar vacío para no cambiar)</label><input type="password" className="input" value={form.password} onChange={e => setForm({...form, password: e.target.value})} /></div>
              <div className="form-group"><label className="form-label">Rol</label><select className="select" value={form.role} onChange={e => setForm({...form, role: e.target.value})}>{ROLES.map(r => <option key={r} value={r}>{ROLE_LABELS[r]}</option>)}</select></div>
              <div className="flex gap-3 justify-between"><button type="button" className="btn" onClick={() => setEditUser(null)}>Cancelar</button><button type="submit" className="btn btn-primary">Guardar Cambios</button></div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
