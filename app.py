import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import time
import random
import heapq

# ==========================================
# BAGIAN 1: STRUKTUR DATA & ALGORITMA
# ==========================================

# Membuat Class Disjoint Set Union (DSU) untuk Kruskal
class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, i):
        if self.parent[i] != i:
            self.parent[i] = self.find(self.parent[i])
        return self.parent[i]

    def union(self, i, j):
        root_i = self.find(i)
        root_j = self.find(j)
        if root_i != root_j:
            if self.rank[root_i] > self.rank[root_j]:
                self.parent[root_j] = root_i
            else:
                self.parent[root_i] = root_j
                if self.rank[root_i] == self.rank[root_j]:
                    self.rank[root_j] += 1
            return True
        return False

# Membuat fungsi untuk membangkitkan graph acak
def generate_graph(num_nodes, density='sparse'):
    while True:
        edges = []
        if density == 'sparse':
            # Mengatur probabilitas kecil untuk graph jarang (Sparse)
            probability = 0.2
        else:
            # Mengatur probabilitas besar untuk graph padat (Dense)
            probability = 0.6
            
        # Menggunakan library NetworkX untuk membuat graph dasar
        G = nx.erdos_renyi_graph(num_nodes, probability)
        
        # Mengecek apakah graph terhubung sepenuhnya (Connected)
        if nx.is_connected(G):
            # Memberikan bobot acak pada setiap edge jika graph valid
            for u, v in G.edges():
                weight = random.randint(1, 100)
                edges.append((u, v, weight))
            return edges
        # Jika graph terputus, ulangi proses pembuatan

# Mengimplementasikan Algoritma Prim
def hitung_prim(graph_data, num_nodes):
    # Mengonversi list edge menjadi adjacency list
    adj = {i: [] for i in range(num_nodes)}
    for u, v, w in graph_data:
        adj[u].append((w, v))
        adj[v].append((w, u))

    pq = [(0, 0)]
    visited = set()
    
    total_biaya = 0 
    
    mst_edges = []
    parent_map = {} 

    # Melakukan iterasi selama priority queue tidak kosong
    while pq:
        w, u = heapq.heappop(pq)
        if u in visited:
            continue
        visited.add(u)
        
        # Menambahkan bobot ke total biaya
        total_biaya += w 
        
        if u in parent_map:
            mst_edges.append((parent_map[u], u))

        for weight, v in adj[u]:
            if v not in visited:
                heapq.heappush(pq, (weight, v))
                parent_map[v] = u 
                
    return total_biaya, mst_edges

# Mengimplementasikan Algoritma Kruskal
def hitung_kruskal(graph_data, num_nodes):
    # Mengurutkan edge berdasarkan bobot terkecil (Sorting)
    sorted_edges = sorted(graph_data, key=lambda x: x[2])
    dsu = DSU(num_nodes)
    
    total_biaya = 0
    mst_edges = []
    
    # Melakukan iterasi untuk setiap edge yang sudah diurutkan
    for u, v, w in sorted_edges:
        # Jika edge menghubungkan dua komponen berbeda, gabungkan
        if dsu.union(u, v):
            total_biaya += w
            mst_edges.append((u, v))
            
    return total_biaya, mst_edges

# ==========================================
# BAGIAN 2: ANTARMUKA PENGGUNA (GUI)
# ==========================================

st.set_page_config(page_title="Optimasi Jaringan Kelompok 5", layout="wide")

# Menampilkan Judul Aplikasi
st.title("Studi Performa MST: Prim vs Kruskal pada Skala Desa")
st.markdown("---")

# Membuat Sidebar untuk Navigasi
st.sidebar.header("Panel Kontrol")
menu = st.sidebar.radio("Pilih Menu:", ["Visualisasi Jaringan", "Benchmark Performa"])

# --- MENU 1: VISUALISASI ---
if menu == "Visualisasi Jaringan":
    st.subheader("Peta Jaringan Kabel Antar Desa & Hasil Optimasi")
    
    # 1. Mengambil Input dari Pengguna
    col_input, col_action = st.columns([1, 2])
    with col_input:
        num_nodes = st.number_input("Jumlah Desa", min_value=3, max_value=30, value=10)
    
    with col_action:
        st.write("")
        st.write("") 
        generate_btn = st.button("Generate Graph Baru & Hitung")

    # 2. Menyimpan data ke Session State (Agar tidak hilang saat refresh)
    if generate_btn:
        # A. Membuat data graph baru
        edges = generate_graph(num_nodes, density='sparse')
        
        # B. Menjalankan kedua algoritma
        biaya_prim, mst_prim = hitung_prim(edges, num_nodes)
        biaya_kruskal, mst_kruskal = hitung_kruskal(edges, num_nodes)
        
        # C. Menentukan posisi node untuk visualisasi
        G_temp = nx.Graph()
        for u, v, w in edges: G_temp.add_edge(u, v, weight=w)
        pos = nx.spring_layout(G_temp, seed=42) 

        # D. Menyimpan hasil ke memori sementara
        st.session_state['edges'] = edges
        st.session_state['pos'] = pos
        st.session_state['res_prim'] = (biaya_prim, mst_prim)
        st.session_state['res_kruskal'] = (biaya_kruskal, mst_kruskal)
        st.session_state['has_data'] = True

    # 3. Menampilkan hasil perhitungan jika data tersedia
    if st.session_state.get('has_data', False):
        
        # Mengambil data dari session state
        edges = st.session_state['edges']
        pos = st.session_state['pos']
        biaya_p, mst_p = st.session_state['res_prim']
        biaya_k, mst_k = st.session_state['res_kruskal']
        
        st.markdown("---")
        
        # Menampilkan perbandingan biaya
        c1, c2, c3 = st.columns([2, 2, 3])
        with c1:
            st.markdown(f"**Biaya Prim:** `{biaya_p}`")
        with c2:
            st.markdown(f"**Biaya Kruskal:** `{biaya_k}`")
        with c3:
            pilihan_tampil = st.radio("Lihat Jalur Algoritma:", ["Prim", "Kruskal"], horizontal=True)

        # Menentukan jalur mana yang akan digambar
        if pilihan_tampil == "Prim":
            mst_edges = mst_p
            warna_jalur = 'red'
        else:
            mst_edges = mst_k
            warna_jalur = 'blue'

        # 4. Melakukan Visualisasi Graph menggunakan Matplotlib
        fig, ax = plt.subplots(figsize=(8, 5))
        G = nx.Graph()
        for u, v, w in edges:
            G.add_edge(u, v, weight=w)

        # Menggambar semua koneksi (transparan)
        nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.1, edge_color='gray')
        # Menggambar jalur hasil MST (tebal)
        nx.draw_networkx_edges(G, pos, ax=ax, edgelist=mst_edges, width=2.5, edge_color=warna_jalur)
        # Menggambar node desa
        nx.draw_networkx_nodes(G, pos, ax=ax, node_size=500, node_color='#4CAF50')
        nx.draw_networkx_labels(G, pos, ax=ax, font_color='white', font_weight='bold')
        
        # Menampilkan label bobot hanya pada jalur MST
        edge_labels = {(u, v): d['weight'] for u, v, d in G.edges(data=True) if (u,v) in mst_edges or (v,u) in mst_edges}
        nx.draw_networkx_edge_labels(G, pos, ax=ax, edge_labels=edge_labels, font_size=9)
        
        st.pyplot(fig)
        
# --- MENU 2: BENCHMARK ---
elif menu == "Benchmark Performa":
    st.subheader("Perbandingan Kecepatan: Prim vs Kruskal")
    
    n_bench = st.sidebar.slider("Jumlah Desa (N) untuk Uji Coba", 50, 500, 100) 
    
    if st.sidebar.button("Mulai Benchmark"):
        with st.spinner('Sedang melakukan simulasi...'):
            # 1. Melakukan pengujian pada Sparse Graph
            edges_sparse = generate_graph(n_bench, density='sparse')
            
            # Mengukur waktu Prim
            start = time.time()
            biaya_prim_s, _ = hitung_prim(edges_sparse, n_bench)
            t_prim_s = (time.time() - start) * 1000
            
            # Mengukur waktu Kruskal
            start = time.time()
            biaya_kruskal_s, _ = hitung_kruskal(edges_sparse, n_bench)
            t_kruskal_s = (time.time() - start) * 1000
            
            # 2. Melakukan pengujian pada Dense Graph
            edges_dense = generate_graph(n_bench, density='dense')
            
            # Mengukur waktu Prim
            start = time.time()
            biaya_prim_d, _ = hitung_prim(edges_dense, n_bench)
            t_prim_d = (time.time() - start) * 1000
            
            # Mengukur waktu Kruskal
            start = time.time()
            biaya_kruskal_d, _ = hitung_kruskal(edges_dense, n_bench)
            t_kruskal_d = (time.time() - start) * 1000
            
        st.write(f"### Hasil Benchmark (N = {n_bench} Desa)")
        
        # --- Hasil Sparse ---
        st.info("**Sparse Graph** (Sedikit Kabel)")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Prim Time", f"{t_prim_s:.4f} ms")
            st.caption(f"Total Biaya: {biaya_prim_s}")
        with col2:
            st.metric("Kruskal Time", f"{t_kruskal_s:.4f} ms")
            st.caption(f"Total Biaya: {biaya_kruskal_s}")

        # Validasi hasil perhitungan
        if biaya_prim_s == biaya_kruskal_s:
            st.success(f"Valid: Total biaya sama ({biaya_prim_s})")
        else:
            st.error("Error: Hasil biaya tidak konsisten!")

        st.markdown("---")

        # --- Hasil Dense ---
        st.warning("**Dense Graph** (Banyak Kabel)")
        col3, col4 = st.columns(2)
        with col3:
            st.metric("Prim Time", f"{t_prim_d:.4f} ms")
            st.caption(f"Total Biaya: {biaya_prim_d}")
        with col4:
            st.metric("Kruskal Time", f"{t_kruskal_d:.4f} ms")
            st.caption(f"Total Biaya: {biaya_kruskal_d}")

        if biaya_prim_d == biaya_kruskal_d:
            st.success(f"Valid: Total biaya sama ({biaya_prim_d})")
        else:
            st.error("Error: Hasil biaya tidak konsisten!")
            
        st.markdown("### Analisis Singkat:")
        if t_prim_d < t_kruskal_d:
            st.write("- Pada **Dense Graph**, algoritma **Prim** lebih cepat.")
        else:
            st.write(f"- Pada **Dense Graph**, algoritma **Kruskal** unggul.")
            
        if t_kruskal_s < t_prim_s:
            st.write("- Pada **Sparse Graph**, algoritma **Kruskal** lebih efisien.")