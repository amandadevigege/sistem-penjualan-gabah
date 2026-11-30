# ==========================================
# VALIDASI INPUT TEKS
# ==========================================

def input_teks_wajib(pesan):
    while True:
        nilai = input(pesan).strip()

        if nilai == "":
            print("Input tidak boleh kosong!")
        else:
            return nilai


# ==========================================
# VALIDASI INPUT ANGKA
# ==========================================

def input_angka(pesan, nilai_minimum=1):
    while True:
        try:
            nilai = int(input(pesan))

            if nilai < nilai_minimum:
                print(f"Nilai minimal adalah {nilai_minimum}!")
            else:
                return nilai

        except ValueError:
            print("Masukkan angka yang valid!")


# ==========================================
# VALIDASI PILIHAN MENU
# ==========================================

def validasi_pilihan(pesan, pilihan_valid):
    while True:
        pilihan = input(pesan).strip()

        if pilihan in pilihan_valid:
            return pilihan
        else:
            print("Pilihan tidak tersedia!")