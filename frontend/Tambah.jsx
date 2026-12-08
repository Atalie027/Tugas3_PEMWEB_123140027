import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import useKoleksi from '../hooks/useKoleksi.js'
import FieldInput from '../components/FieldInput.jsx'
import './Tambah.css'

import { useRef, useState } from 'react'

const API_AI = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export default function Tambah() {
    const { tambah } = useKoleksi()
    const navigate = useNavigate()
    const [form, setForm] = useState(AWAL)
    const [galat, setGalat] = useState('')

        const [memuat, setMemuat] = useState(false)
    const [dariAI, setDariAI] = useState(false)
    const [galatAI, setGalatAI] = useState('')
    const kontrol = useRef(null)

    const sarankan = async () => {
        if (form.judul.trim().length < 3) {
            setGalatAI('Isi judul dulu (minimal 3 karakter).')
            return
        }
        setGalatAI('')
        setMemuat(true)
        kontrol.current = new AbortController()
        try {
            const res = await fetch(`${API_AI}/saran-kategori`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ judul: form.judul.trim(), alamat: form.alamat }),
                signal: kontrol.current.signal,
            })
            if (res.status === 502) {
                setGalatAI('Layanan AI bermasalah. Pilih kategori secara manual.')
                return
            }
            if (!res.ok) {
                setGalatAI(`Saran gagal (status ${res.status}). Pilih kategori secara manual.`)
                return
            }
            const { kategori } = await res.json()
            setForm((f) => ({ ...f, kategori }))
            setDariAI(true)
        } catch (err) {
            setGalatAI(err.name === 'AbortError' ? 'Saran dibatalkan.' : 'Tidak dapat terhubung ke layanan AI.')
        } finally {
            setMemuat(false)
        }
    }

    const batalSaran = () => kontrol.current?.abort()

    const ubah = (e) => setForm({ ...form, [e.target.name]: e.target.value })

    const simpan = (e) => {
        e.preventDefault()
        if (form.judul.trim().length < 3) {
            setGalat('Judul wajib diisi, minimal 3 karakter.')
            return
        }
        tambah({ ...form, judul: form.judul.trim(), hargaRataRata: Number(form.hargaRataRata) })
        navigate('/koleksi')
    }

    return (
        <form className="formulir" onSubmit={simpan} noValidate>
            <h1>Tambah Tempat Makan</h1>

            <FieldInput nama="judul" label="Judul" nilai={form.judul} onUbah={ubah} />
            {galat && <p role="alert">{galat}</p>}

            <label htmlFor="kategori">Kategori</label>
            <select id="kategori" name="kategori" value={form.kategori} onChange={ubah}>
                <option>Nasi</option>
                <option>Mie Bakso</option>
                <option>Minuman</option>
                <option>Jajanan</option>
            </select>

            <FieldInput nama="alamat" label="Alamat" nilai={form.alamat} onUbah={ubah} />
            <FieldInput nama="hargaRataRata" label="Harga Rata-rata (Rp)" tipe="number" nilai={form.hargaRataRata} onUbah={ubah}/>
            <FieldInput nama="jamBuka" label="Jam Buka" nilai={form.jamBuka} onUbah={ubah} />

            <button type="submit">Simpan</button>
        </form>
    )
}
