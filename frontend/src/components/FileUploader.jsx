import { useState, useRef } from 'react';
import api from '../api/client';
import { useToast } from './Toast';
import './FileUploader.css';

export default function FileUploader({ taskId, machineId, courseId, onUpload }) {
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const fileRef = useRef(null);
  const toast = useToast();

  const handleFiles = async (files) => {
    if (!files || files.length === 0) return;
    setUploading(true);

    for (const file of files) {
      const formData = new FormData();
      formData.append('file', file);
      if (taskId) formData.append('task_id', taskId);
      if (machineId) formData.append('machine_id', machineId);
      if (courseId) formData.append('course_id', courseId);

      try {
        await api.post('/files/upload', formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
        });
        toast.success(`Archivo "${file.name}" subido`);
      } catch (err) {
        toast.error(`Error subiendo "${file.name}"`);
      }
    }

    setUploading(false);
    if (onUpload) onUpload();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    handleFiles(e.dataTransfer.files);
  };

  return (
    <div
      className={`file-uploader ${dragOver ? 'file-uploader-active' : ''}`}
      onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
      onClick={() => fileRef.current?.click()}
    >
      <input
        ref={fileRef}
        type="file"
        multiple
        style={{ display: 'none' }}
        onChange={(e) => handleFiles(e.target.files)}
      />
      {uploading ? (
        <div className="file-uploader-spinner" />
      ) : (
        <>
          <span className="file-uploader-icon">📎</span>
          <span className="file-uploader-text">
            Arrastra archivos aquí o haz clic para seleccionar
          </span>
        </>
      )}
    </div>
  );
}

export function FileList({ files, onDelete, canDelete }) {
  if (!files || files.length === 0) return null;

  return (
    <div className="file-list">
      {files.map(file => (
        <div key={file.id} className="file-item">
          <span className="file-item-icon">
            {file.content_type?.startsWith('image/') ? '🖼️' :
             file.content_type?.includes('pdf') ? '📄' : '📎'}
          </span>
          <a
            href={`/uploads/${file.file_path?.split('/').pop()}`}
            target="_blank"
            rel="noopener noreferrer"
            className="file-item-name"
          >
            {file.filename}
          </a>
          <span className="file-item-size">
            {file.file_size ? `${(file.file_size / 1024).toFixed(0)} KB` : ''}
          </span>
          {canDelete && onDelete && (
            <button className="file-item-delete" onClick={() => onDelete(file.id)} title="Eliminar">×</button>
          )}
        </div>
      ))}
    </div>
  );
}
