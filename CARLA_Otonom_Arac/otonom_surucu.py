"""CARLA'da BasicAgent kullanan basit, aciklamali otonom surus baslangici.

Bu program CARLA simülatörüne bağlanır, bir araç oluşturur ve harita üzerinde
hedefler arasında sürer. Gerçek araç kontrolü veya kamera/LiDAR algılaması yapmaz.
"""

from __future__ import annotations

import math
import os
import random
import sys
import time
from pathlib import Path


# CARLA'nın yanında gelen rota planlama kodlarının yerini Python'a bildiriyoruz.
CARLA_HOME = Path(os.environ.get("CARLA_HOME", r"C:\CARLA_0.9.16"))
AGENTS_FOLDER = CARLA_HOME / "PythonAPI" / "carla"
if not AGENTS_FOLDER.is_dir():
    raise SystemExit(
        f"CARLA agents klasörü bulunamadı: {AGENTS_FOLDER}\n"
        "CARLA_HOME ayarının C:\\CARLA_0.9.16 olduğundan emin olun."
    )
sys.path.insert(0, str(AGENTS_FOLDER))

import carla  # noqa: E402  (CARLA_HOME ayarından sonra yükleniyor)
from agents.navigation.basic_agent import BasicAgent  # noqa: E402


HOST = "127.0.0.1"
PORT = 2000
HEDEF_HIZ_KMH = 15.0
HEDEF_UZAKLIK_METRE = 80.0
ARACLARDAN_GUVENLI_MESAFE_METRE = 12.0


def hedef_sec(spawn_noktalari: list[carla.Transform], mevcut: carla.Location):
    """Başlangıçtan uzakta bir sonraki harita hedefini seçer."""
    uygun_hedefler = [
        nokta
        for nokta in spawn_noktalari
        if nokta.location.distance(mevcut) >= HEDEF_UZAKLIK_METRE
    ]
    if not uygun_hedefler:
        uygun_hedefler = spawn_noktalari
    return random.choice(uygun_hedefler)


def arac_olustur(world: carla.World) -> carla.Vehicle:
    """Boş bir araç başlangıç noktasında bir araç oluşturur."""
    blueprint_library = world.get_blueprint_library()
    araclar = blueprint_library.filter("vehicle.*")
    cybertruck = blueprint_library.filter("vehicle.tesla.cybertruck")
    blueprint = random.choice(cybertruck if cybertruck else araclar)
    blueprint.set_attribute("role_name", "otonom_arac")

    if blueprint.has_attribute("color"):
        renkler = blueprint.get_attribute("color").recommended_values
        if renkler:
            blueprint.set_attribute("color", random.choice(renkler))

    spawn_noktalari = list(world.get_map().get_spawn_points())
    # Haritada önceden bulunan park etmiş/ hareketli araçlardan uzak noktaları
    # dene. try_spawn_actor çarpışmayı kontrol eder; bu mesafe payı büyük
    # araçların birbirine çok yakın başlayıp sıkışmasını da azaltır.
    diger_arac_konumlari = [
        diger_arac.get_location()
        for diger_arac in world.get_actors().filter("vehicle.*")
        if diger_arac.is_alive
    ]
    spawn_noktalari = [
        nokta
        for nokta in spawn_noktalari
        if all(
            nokta.location.distance(konum) >= ARACLARDAN_GUVENLI_MESAFE_METRE
            for konum in diger_arac_konumlari
        )
    ]
    random.shuffle(spawn_noktalari)
    for nokta in spawn_noktalari:
        arac = world.try_spawn_actor(blueprint, nokta)
        if arac is not None:
            return arac

    raise RuntimeError(
        "Uygun bir başlangıç noktası bulunamadı. Haritadaki araçları temizleyip tekrar deneyin."
    )


def main() -> None:
    arac = None
    try:
        # Client, açık CARLA simülatörünün yerel 2000 numaralı portuna bağlanır.
        client = carla.Client(HOST, PORT)
        client.set_timeout(30.0)
        world = client.get_world()
        harita = world.get_map()
        spawn_noktalari = list(harita.get_spawn_points())
        if len(spawn_noktalari) < 2:
            raise RuntimeError("Bu haritada sürüş için yeterli başlangıç/hedef noktası yok.")

        arac = arac_olustur(world)
        print(f"Harita: {harita.name}")
        print(f"Araç: {arac.type_id}")
        print("Durdurmak için bu terminalde Ctrl+C tuşlarına basın.")

        # BasicAgent, CARLA yol ağında hedefe giden rotayı ve direksiyon/fren/gazı hesaplar.
        surucu = BasicAgent(arac, target_speed=HEDEF_HIZ_KMH)
        surucu.follow_speed_limits(True)
        hedef = hedef_sec(spawn_noktalari, arac.get_location())
        surucu.set_destination(hedef.location)
        print(f"İlk hedef: {hedef.location}")

        son_bilgi_zamani = 0.0
        while True:
            # Simülatörün bir sonraki fizik adımını bekleriz.
            world.wait_for_tick()

            if not arac.is_alive:
                raise RuntimeError("Araç simülatörde artık etkin değil.")

            if surucu.done():
                hedef = hedef_sec(spawn_noktalari, arac.get_location())
                surucu.set_destination(hedef.location)
                print(f"Yeni hedef: {hedef.location}")

            # Agent'ın ürettiği kontrolü araca uygularız.
            kontrol = surucu.run_step()
            kontrol.manual_gear_shift = False
            arac.apply_control(kontrol)

            # Terminalde hız ve konumu arada sırada gösteririz.
            simdi = time.monotonic()
            if simdi - son_bilgi_zamani >= 3.0:
                hiz = arac.get_velocity()
                hiz_kmh = 3.6 * math.sqrt(hiz.x**2 + hiz.y**2 + hiz.z**2)
                konum = arac.get_location()
                print(
                    f"Hız: {hiz_kmh:4.1f} km/sa | "
                    f"Konum: x={konum.x:6.1f}, y={konum.y:6.1f}"
                )
                son_bilgi_zamani = simdi

    except KeyboardInterrupt:
        print("\nSürüş kullanıcı tarafından durduruldu.")
    finally:
        # Program durduğunda oluşturduğumuz aracı simülatörden kaldırırız.
        if arac is not None and arac.is_alive:
            arac.destroy()
            print("Otonom araç simülatörden kaldırıldı.")


if __name__ == "__main__":
    main()
