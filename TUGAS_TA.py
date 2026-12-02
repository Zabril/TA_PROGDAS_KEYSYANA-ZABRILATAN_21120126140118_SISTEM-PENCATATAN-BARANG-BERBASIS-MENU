import tkinter as tk
from tkinter import messagebox, ttk
from abc import ABC, abstractmethod
from datetime import datetime

NAMA_PEMBUAT, NIM_PEMBUAT = "Keysyana Zabrilata", "21120126140118"
KATEGORI = ["Elektronik", "ATK", "Makanan & Minuman", "Perabot", "Lainnya"]
SATUAN = ["pcs", "unit", "box", "pack", "kg"]
MENU_TAB = [["barang", "Data Barang"], ["transaksi", "Masuk / Keluar"],
            ["antrean", "Antrean (Queue)"], ["riwayat", "Riwayat & Undo"]]
WARNA = {"bg": "#f1f5f9", "card": "#ffffff", "primary": "#2563eb",
         "success": "#16a34a", "danger": "#dc2626", "warn": "#d97706"}

def validasi_angka(teks, field, minimal=1):
    try:
        n = int(teks.strip())
    except ValueError:
        raise ValueError(f"{field} harus berupa angka bulat!")
    if n < minimal:
        raise ValueError(f"{field} minimal {minimal}!")
    return n

gabung_teks = lambda *baris: "\n".join(baris)  

class Stack:
    def __init__(self, maks=30):
        self.__data, self.__maks = [], maks
    def isEmpty(self): return len(self.__data) == 0
    def push(self, item):
        if len(self.__data) >= self.__maks: return False
        self.__data.append(item); return True
    def pop(self): return None if self.isEmpty() else self.__data.pop()
    def peek(self): return None if self.isEmpty() else self.__data[-1]
    def size(self): return len(self.__data)

class Queue:
    def __init__(self, maks=20):
        self.__data, self.__maks = [], maks
    def isEmpty(self): return len(self.__data) == 0
    def enqueue(self, item):
        if len(self.__data) >= self.__maks: return False
        self.__data.append(item); return True
    def dequeue(self): return None if self.isEmpty() else self.__data.pop(0)
    def peek(self): return None if self.isEmpty() else self.__data[0]
    def toList(self): return list(self.__data)

class Barang:
    def __init__(self, kode, nama, kategori, satuan, stok_min=5):
        self.__kode, self.__nama = kode, nama
        self.__kategori, self.__satuan = kategori, satuan
        self.__stok, self.__stok_min = 0, stok_min

    def getKode(self): return self.__kode
    def getNama(self): return self.__nama
    def getKategori(self): return self.__kategori
    def getSatuan(self): return self.__satuan
    def getStok(self): return self.__stok
    def getStokMin(self): return self.__stok_min
    def setStokMin(self, v): self.__stok_min = v

    def tambahStok(self, jml): self.__stok += jml
    def kurangiStok(self, jml):
        if jml > self.__stok: return False
        self.__stok -= jml; return True

    def getStatus(self):
        if self.__stok == 0: return "Habis"
        elif self.__stok <= self.__stok_min: return "Menipis"
        return "Aman"

class Transaksi(ABC):
    def __init__(self, no, barang, jumlah, ket):
        self._no, self._barang, self._jumlah, self._ket = no, barang, jumlah, ket
        self._waktu = datetime.now().strftime("%d-%m %H:%M")
        self._batal = False

    def getNo(self): return self._no
    def getBarang(self): return self._barang
    def getJumlah(self): return self._jumlah
    def getKet(self): return self._ket
    def getWaktu(self): return self._waktu
    def isBatal(self): return self._batal
    def setBatal(self): self._batal = True

    @abstractmethod
    def getJenis(self): pass
    @abstractmethod
    def terapkan(self): pass
    @abstractmethod
    def batalkan(self): pass

class BarangMasuk(Transaksi):
    def getJenis(self): return "MASUK"
    def terapkan(self): self._barang.tambahStok(self._jumlah); return True
    def batalkan(self): return self._barang.kurangiStok(self._jumlah)

class BarangKeluar(Transaksi):
    def getJenis(self): return "KELUAR"
    def terapkan(self): return self._barang.kurangiStok(self._jumlah)
    def batalkan(self): self._barang.tambahStok(self._jumlah); return True

class Gudang:
    def __init__(self):
        self.__barang = {}
        self.__riwayat = []
        self.__undo = Stack()
        self.__antrean = Queue()

    def kodeBaru(self):
        n = len(self.__barang) + 1
        while f"BRG-{n:03d}" in self.__barang: n += 1   
        return f"BRG-{n:03d}"

    def tambahBarang(self, kode, nama, kat, sat, stok_min):
        for b in self.__barang.values():               
            if b.getNama().lower() == nama.lower():
                return False, f"Barang '{nama}' sudah terdaftar!"
        self.__barang[kode] = Barang(kode, nama, kat, sat, stok_min)
        return True, f"Barang '{nama}' ({kode}) ditambahkan."

    def hapusBarang(self, kode):
        b = self.__barang.get(kode)
        if not b: return False, "Barang tidak ditemukan."
        if any(t.getBarang() is b for t in self.__riwayat):
            return False, "Barang sudah punya riwayat transaksi, tidak bisa dihapus."
        if any(p["barang"] is b for p in self.__antrean.toList()):
            return False, "Barang masih ada di antrean keluar."
        del self.__barang[kode]
        return True, f"Barang '{b.getNama()}' dihapus."

    def getBarang(self, kode): return self.__barang.get(kode)
    def cariBarang(self, kata="", hanya_menipis=False):
        k = kata.strip().lower()
        hasil = [b for b in self.__barang.values()
                 if (k in b.getKode().lower() or k in b.getNama().lower())
                 and (not hanya_menipis or b.getStatus() != "Aman")]
        return sorted(hasil, key=lambda x: x.getKode())

    def catatTransaksi(self, jenis, kode, jumlah, ket):
        b = self.__barang.get(kode)
        if not b: return False, "Pilih barang terlebih dahulu!"
        no = len(self.__riwayat) + 1
        trx = BarangMasuk(no, b, jumlah, ket) if jenis == "MASUK" else BarangKeluar(no, b, jumlah, ket)
        if not trx.terapkan():                         
            return False, f"Stok {b.getNama()} tidak cukup (sisa {b.getStok()} {b.getSatuan()})."
        self.__riwayat.append(trx)
        self.__undo.push(trx)
        return True, f"{jenis} {jumlah} {b.getSatuan()} {b.getNama()} berhasil. Stok: {b.getStok()}."

    def undoTerakhir(self):
        trx = self.__undo.peek()
        if not trx: return False, "Tidak ada transaksi untuk di-undo."
        if not trx.batalkan():
            return False, "Undo gagal: stok saat ini tidak mencukupi."
        self.__undo.pop(); trx.setBatal()
        return True, f"Transaksi #{trx.getNo()} ({trx.getBarang().getNama()}) dibatalkan."

    def getTopUndo(self): return self.__undo.peek()

    def tambahAntrean(self, kode, jumlah, tujuan):
        b = self.__barang.get(kode)
        if not b: return False, "Pilih barang terlebih dahulu!"
        data = {"barang": b, "jumlah": jumlah, "tujuan": tujuan,
                "waktu": datetime.now().strftime("%d-%m %H:%M")}
        if not self.__antrean.enqueue(data): return False, "Antrean penuh!"
        return True, f"Permintaan {b.getNama()} ({jumlah}) masuk antrean."

    def prosesAntrean(self):
        depan = self.__antrean.peek()
        if not depan: return False, "Antrean kosong."
        ok, pesan = self.catatTransaksi("KELUAR", depan["barang"].getKode(),
                                        depan["jumlah"], f"Antrean: {depan['tujuan']}")
        if ok: self.__antrean.dequeue()
        return ok, pesan

    def getAntrean(self): return self.__antrean.toList()
    def getRiwayat(self, filter_jenis="SEMUA", sembunyi_batal=False):
        return [t for t in reversed(self.__riwayat)
                if (filter_jenis == "SEMUA" or t.getJenis() == filter_jenis)
                and (not sembunyi_batal or not t.isBatal())]

    def statistik(self):
        masuk = keluar = 0
        for t in self.__riwayat:
            if t.isBatal(): continue
            match t.getJenis():                        
                case "MASUK": masuk += t.getJumlah()
                case "KELUAR": keluar += t.getJumlah()
        menipis = sum(1 for b in self.__barang.values() if b.getStatus() != "Aman")
        return len(self.__barang), sum(b.getStok() for b in self.__barang.values()), masuk, keluar, menipis

    def muatContoh(self):
        for i, (nm, kt, st, mn, awal) in enumerate([
            ("Laptop ASUS", "Elektronik", "unit", 3, 10),
            ("Kertas A4", "ATK", "pack", 10, 8),
            ("Pulpen Box", "ATK", "box", 5, 20)], 1):
            kd = f"BRG-{i:03d}"
            self.tambahBarang(kd, nm, kt, st, mn)
            self.catatTransaksi("MASUK", kd, awal, "Stok awal")
        self.tambahAntrean("BRG-001", 2, "Lab Komputer")
        self.__undo = Stack()


class AplikasiGudang:
    def __init__(self, root):
        self.root = root
        self.gudang = Gudang()
        self.gudang.muatContoh()
        root.title(f"CEKGUDANGCO - {NAMA_PEMBUAT} ({NIM_PEMBUAT})")
        root.geometry("980x620")
        root.configure(bg=WARNA["bg"])

        ttk.Style().theme_use("clam")
        self.buat_header_ringkasan()
        self.buat_notebook_menu()
        self.lbl_status = tk.Label(root, text="Siap digunakan.", anchor="w",
                                   bg="#e2e8f0", padx=12, pady=6)
        self.lbl_status.pack(fill="x", side="bottom")
        self.segarkan_semua()

    def status(self, pesan, ok=True):
        self.lbl_status.configure(
            text=("✔ " if ok else "✖ ") + pesan,
            bg="#dcfce7" if ok else "#fee2e2", fg="#166534" if ok else "#991b1b")

    def buat_tabel(self, induk, kolom, tinggi=9):
        frame = tk.Frame(induk)
        tv = ttk.Treeview(frame, columns=[k[0] for k in kolom], show="headings", height=tinggi)
        for cid, judul, lebar in kolom:
            tv.heading(cid, text=judul); tv.column(cid, width=lebar, anchor="center")
        sb = ttk.Scrollbar(frame, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        tv.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
        tv.tag_configure("Habis", foreground=WARNA["danger"])
        tv.tag_configure("Menipis", foreground=WARNA["warn"])
        tv.tag_configure("MASUK", foreground=WARNA["success"])
        tv.tag_configure("KELUAR", foreground=WARNA["primary"])
        tv.tag_configure("batal", foreground="#94a3b8")
        return frame, tv

    def buat_header_ringkasan(self):
        top = tk.Frame(self.root, bg=WARNA["bg"])
        top.pack(fill="x", padx=14, pady=(12, 6))
        self.lbl_stat = []
        for judul, warna in [("Jenis Barang", WARNA["primary"]), ("Total Stok", "#0891b2"),
                             ("Total Masuk", WARNA["success"]), ("Total Keluar", "#7c3aed"),
                             ("Perlu Restok", WARNA["warn"])]:
            card = tk.Frame(top, bg=WARNA["card"], highlightbackground="#cbd5e1", highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=4)
            tk.Frame(card, bg=warna, height=3).pack(fill="x")
            lbl = tk.Label(card, text="0", font=("Segoe UI", 16, "bold"), bg=WARNA["card"])
            lbl.pack(anchor="w", padx=10, pady=(4, 0))
            tk.Label(card, text=judul, font=("Segoe UI", 9), fg="#64748b", bg=WARNA["card"]).pack(anchor="w", padx=10, pady=(0, 6))
            self.lbl_stat.append(lbl)

    def buat_notebook_menu(self):
        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=14, pady=6)
        self.tabs = {}
        for key, title in MENU_TAB:
            f = tk.Frame(nb, bg=WARNA["card"], padx=14, pady=12)
            nb.add(f, text=f"  {title}  ")
            self.tabs[key] = f

        self.isi_tab_barang(self.tabs["barang"])
        self.isi_tab_transaksi(self.tabs["transaksi"])
        self.isi_tab_antrean(self.tabs["antrean"])
        self.isi_tab_riwayat(self.tabs["riwayat"])

    def isi_tab_barang(self, parent):
        kiri = tk.Frame(parent, bg=WARNA["card"])
        kiri.pack(side="left", fill="y", padx=(0, 14))
        tk.Label(kiri, text="Tambah Barang Baru", font=("Segoe UI", 11, "bold"), bg=WARNA["card"]).pack(anchor="w", pady=(0, 8))

        self.var_kode = tk.StringVar()
        self.e_nama = ttk.Entry(kiri, width=26)
        self.cb_kat = ttk.Combobox(kiri, values=KATEGORI, state="readonly", width=24)
        self.cb_sat = ttk.Combobox(kiri, values=SATUAN, state="readonly", width=24)
        self.e_min = ttk.Entry(kiri, width=26)
        self.e_awal = ttk.Entry(kiri, width=26)

        for lbl, widget in [
            ("Kode Otomatis", ttk.Entry(kiri, textvariable=self.var_kode, state="readonly", width=26)),
            ("Nama Barang", self.e_nama),
            ("Kategori", self.cb_kat),
            ("Satuan", self.cb_sat),
            ("Stok Minimum", self.e_min),
            ("Stok Awal", self.e_awal)]:
            tk.Label(kiri, text=lbl, bg=WARNA["card"], font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 0))
            widget.pack(anchor="w")
        self.cb_kat.current(0); self.cb_sat.current(0)
        self.e_min.insert(0, "5"); self.e_awal.insert(0, "0")

        ttk.Button(kiri, text="Simpan Barang", command=self.aksi_tambah_barang).pack(fill="x", pady=(12, 4))
        ttk.Button(kiri, text="Hapus Terpilih", command=self.aksi_hapus_barang).pack(fill="x")

        kanan = tk.Frame(parent, bg=WARNA["card"])
        kanan.pack(side="left", fill="both", expand=True)
        bar = tk.Frame(kanan, bg=WARNA["card"]); bar.pack(fill="x", pady=(0, 6))
        tk.Label(bar, text="Cari:", bg=WARNA["card"]).pack(side="left")
        self.var_cari = tk.StringVar()
        self.var_cari.trace_add("write", lambda *_: self.segarkan_barang())
        ttk.Entry(bar, textvariable=self.var_cari, width=24).pack(side="left", padx=6)
        self.var_menipis = tk.IntVar()
        ttk.Checkbutton(bar, text="Hanya Stok Menipis/Habis", variable=self.var_menipis,
                        command=self.segarkan_barang).pack(side="left", padx=8)

        frm, self.tv_barang = self.buat_tabel(kanan, [
            ("kode", "Kode", 80), ("nama", "Nama Barang", 180), ("kat", "Kategori", 120),
            ("stok", "Stok", 90), ("min", "Min", 50), ("status", "Status", 80)], tinggi=13)
        frm.pack(fill="both", expand=True)

    def isi_tab_transaksi(self, parent):
        kiri = tk.Frame(parent, bg=WARNA["card"])
        kiri.pack(side="left", fill="y", padx=(0, 14))
        tk.Label(kiri, text="Catat Transaksi Gudang", font=("Segoe UI", 11, "bold"), bg=WARNA["card"]).pack(anchor="w", pady=(0, 6))

        self.var_jenis = tk.StringVar(value="MASUK")
        r_frm = tk.Frame(kiri, bg=WARNA["card"]); r_frm.pack(anchor="w", pady=4)
        for val, teks in [("MASUK", "Barang Masuk"), ("KELUAR", "Keluar Langsung"), ("ANTREAN", "Masuk Antrean")]:
            ttk.Radiobutton(r_frm, text=teks, variable=self.var_jenis, value=val).pack(anchor="w")

        tk.Label(kiri, text="Pilih Barang", bg=WARNA["card"]).pack(anchor="w", pady=(6, 0))
        self.cb_trx_barang = ttk.Combobox(kiri, state="readonly", width=28)
        self.cb_trx_barang.pack(anchor="w")

        tk.Label(kiri, text="Jumlah", bg=WARNA["card"]).pack(anchor="w", pady=(6, 0))
        self.e_trx_jml = ttk.Entry(kiri, width=30); self.e_trx_jml.pack(anchor="w")

        tk.Label(kiri, text="Keterangan / Tujuan", bg=WARNA["card"]).pack(anchor="w", pady=(6, 0))
        self.e_trx_ket = ttk.Entry(kiri, width=30); self.e_trx_ket.pack(anchor="w")

        ttk.Button(kiri, text="Proses Transaksi", command=self.aksi_transaksi).pack(fill="x", pady=14)

        kanan = tk.Frame(parent, bg=WARNA["card"])
        kanan.pack(side="left", fill="both", expand=True)
        tk.Label(kanan, text="10 Transaksi Terakhir", font=("Segoe UI", 11, "bold"), bg=WARNA["card"]).pack(anchor="w", pady=(0, 6))
        frm, self.tv_trx_baru = self.buat_tabel(kanan, [
            ("waktu", "Waktu", 100), ("jenis", "Jenis", 80),
            ("barang", "Barang", 180), ("jml", "Jumlah", 80), ("ket", "Keterangan", 150)], tinggi=13)
        frm.pack(fill="both", expand=True)

    def isi_tab_antrean(self, parent):
        tk.Label(parent, text="Antrean Permintaan Barang Keluar (FIFO - First In First Out)",
                 font=("Segoe UI", 11, "bold"), bg=WARNA["card"]).pack(anchor="w", pady=(0, 8))
        frm, self.tv_antrean = self.buat_tabel(parent, [
            ("urut", "No", 50), ("kode", "Kode", 90), ("barang", "Barang", 180),
            ("jml", "Jumlah", 90), ("tujuan", "Tujuan", 180), ("waktu", "Waktu", 110)], tinggi=11)
        frm.pack(fill="both", expand=True)
        ttk.Button(parent, text="Proses Antrean Terdepan (Dequeue)",
                   command=self.aksi_proses_antrean).pack(anchor="e", pady=(10, 0))

    def isi_tab_riwayat(self, parent):
        bar = tk.Frame(parent, bg=WARNA["card"]); bar.pack(fill="x", pady=(0, 8))
        self.var_filter = tk.StringVar(value="SEMUA")
        for val, teks in [("SEMUA", "Semua"), ("MASUK", "Masuk"), ("KELUAR", "Keluar")]:
            ttk.Radiobutton(bar, text=teks, variable=self.var_filter, value=val,
                            command=self.segarkan_riwayat).pack(side="left", padx=(0, 10))
        self.var_sembunyi = tk.IntVar()
        ttk.Checkbutton(bar, text="Sembunyikan Dibatalkan", variable=self.var_sembunyi,
                        command=self.segarkan_riwayat).pack(side="left", padx=10)
        ttk.Button(bar, text="Undo Transaksi Terakhir (Stack)",
                   command=self.aksi_undo).pack(side="right")

        frm, self.tv_riwayat = self.buat_tabel(parent, [
            ("no", "No", 50), ("waktu", "Waktu", 100), ("jenis", "Jenis", 80),
            ("barang", "Barang", 180), ("jml", "Jumlah", 90),
            ("ket", "Keterangan", 160), ("status", "Status", 90)], tinggi=12)
        frm.pack(fill="both", expand=True)

    def aksi_tambah_barang(self):
        nama = self.e_nama.get().strip()
        if not nama: return messagebox.showerror("Error", "Nama barang wajib diisi!")
        try:
            s_min = validasi_angka(self.e_min.get(), "Stok minimum", 0)
            awal = validasi_angka(self.e_awal.get(), "Stok awal", 0)
        except ValueError as e:
            return messagebox.showerror("Error", str(e))
        kode = self.var_kode.get()
        ok, pesan = self.gudang.tambahBarang(kode, nama, self.cb_kat.get(), self.cb_sat.get(), s_min)
        if not ok: return messagebox.showerror("Gagal", pesan)
        if awal > 0: self.gudang.catatTransaksi("MASUK", kode, awal, "Stok awal")
        self.e_nama.delete(0, "end"); self.e_awal.delete(0, "end"); self.e_awal.insert(0, "0")
        self.segarkan_semua(); self.status(pesan)

    def aksi_hapus_barang(self):
        pilih = self.tv_barang.selection()
        if not pilih: return messagebox.showwarning("Info", "Pilih barang di tabel dulu.")
        ok, pesan = self.gudang.hapusBarang(pilih[0])
        if ok: self.segarkan_semua(); self.status(pesan)
        else: messagebox.showerror("Gagal", pesan)

    def aksi_transaksi(self):
        kode = self.cb_trx_barang.get().split(" - ")[0] if self.cb_trx_barang.get() else ""
        ket = self.e_trx_ket.get().strip() or "-"
        try:
            jml = validasi_angka(self.e_trx_jml.get(), "Jumlah", 1)
        except ValueError as e:
            return messagebox.showerror("Error", str(e))
        jenis = self.var_jenis.get()
        if jenis == "ANTREAN":
            ok, pesan = self.gudang.tambahAntrean(kode, jml, ket)
        else:
            ok, pesan = self.gudang.catatTransaksi(jenis, kode, jml, ket)
        if ok:
            self.e_trx_jml.delete(0, "end"); self.e_trx_ket.delete(0, "end")
            self.segarkan_semua(); self.status(pesan)
        else: messagebox.showerror("Gagal", pesan)

    def aksi_proses_antrean(self):
        ok, pesan = self.gudang.prosesAntrean()
        if ok: self.segarkan_semua(); self.status(pesan)
        else: messagebox.showwarning("Info", pesan)

    def aksi_undo(self):
        top = self.gudang.getTopUndo()
        if not top: return messagebox.showinfo("Info", "Tidak ada transaksi untuk di-undo.")
        tanya = gabung_teks("Batalkan transaksi terakhir?",
                            f"#{top.getNo()} {top.getJenis()} - {top.getBarang().getNama()} ({top.getJumlah()})")
        if not messagebox.askyesno("Konfirmasi Undo", tanya): return
        ok, pesan = self.gudang.undoTerakhir()
        if ok: self.segarkan_semua(); self.status(pesan)
        else: messagebox.showerror("Gagal", pesan)

    def segarkan_barang(self):
        self.tv_barang.delete(*self.tv_barang.get_children())
        for b in self.gudang.cariBarang(self.var_cari.get(), self.var_menipis.get() == 1):
            self.tv_barang.insert("", "end", iid=b.getKode(), tags=(b.getStatus(),), values=(
                b.getKode(), b.getNama(), b.getKategori(), f"{b.getStok()} {b.getSatuan()}",
                b.getStokMin(), b.getStatus()))

    def segarkan_riwayat(self):
        self.tv_riwayat.delete(*self.tv_riwayat.get_children())
        for t in self.gudang.getRiwayat(self.var_filter.get(), self.var_sembunyi.get() == 1):
            tag = "batal" if t.isBatal() else t.getJenis()
            self.tv_riwayat.insert("", "end", tags=(tag,), values=(
                t.getNo(), t.getWaktu(), t.getJenis(), t.getBarang().getNama(),
                f"{t.getJumlah()} {t.getBarang().getSatuan()}", t.getKet(),
                "Dibatalkan" if t.isBatal() else "Berhasil"))

    def segarkan_semua(self):
        for lbl, val in zip(self.lbl_stat, self.gudang.statistik()):
            lbl.configure(text=str(val))
        self.var_kode.set(self.gudang.kodeBaru())
        self.segarkan_barang()
        self.cb_trx_barang["values"] = [f"{b.getKode()} - {b.getNama()} (Stok: {b.getStok()})"
                                        for b in self.gudang.cariBarang()]
        self.tv_trx_baru.delete(*self.tv_trx_baru.get_children())
        for t in self.gudang.getRiwayat()[:10]:
            self.tv_trx_baru.insert("", "end", tags=("batal" if t.isBatal() else t.getJenis(),),
                                    values=(t.getWaktu(), t.getJenis(), t.getBarang().getNama(),
                                            t.getJumlah(), t.getKet()))
        self.tv_antrean.delete(*self.tv_antrean.get_children())
        for i, p in enumerate(self.gudang.getAntrean(), 1):
            b = p["barang"]
            self.tv_antrean.insert("", "end", values=(i, b.getKode(), b.getNama(),
                                                      f"{p['jumlah']} {b.getSatuan()}", p["tujuan"], p["waktu"]))
        self.segarkan_riwayat()

if __name__ == "__main__":
    root = tk.Tk()
    AplikasiGudang(root)
    root.mainloop()