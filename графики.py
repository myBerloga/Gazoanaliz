import serial
import re
import time
import csv
from datetime import datetime
import matplotlib.pyplot as plt

# --- НАСТРОЙКИ ---
SERIAL_PORT = 'COM3'       # Укажите ваш порт ('COM3', 'COM4' и т.д.)
BAUD_RATE = 115200         # Скорость должна совпадать с Arduino
DURATION_SEC = 10 * 60     # Длительность замера: 10 минут (600 секунд)

timestamp_tag = datetime.now().strftime('%Y%m%d_%H%M%S')
CSV_FILENAME = f"sound_speed_log_{timestamp_tag}.csv"
PNG_FILENAME = f"sound_speed_plot_{timestamp_tag}.png"

time_elapsed = []   # Время с начала эксперимента (сек)
flight_times = []   # Время пролета (мкс)
sound_speeds = []   # Скорость звука (м/с)

# Подключение к Arduino
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.5)
    time.sleep(2)  # Пауза на перезагрузку контроллера
    ser.reset_input_buffer()
    print(f"Подключено к {SERIAL_PORT}. Сбор данных на {DURATION_SEC // 60} минут запущен...")
    print(f"Лог пишется в: {CSV_FILENAME}\n")
except Exception as e:
    print(f"Ошибка подключения к {SERIAL_PORT}: {e}")
    exit()

csv_file = open(CSV_FILENAME, mode='w', newline='', encoding='utf-8')
csv_writer = csv.writer(csv_file)
csv_writer.writerow(['Timestamp', 'Elapsed_Sec', 'Flight_Time_us', 'Speed_m_s'])

pattern = re.compile(r"Время.*?:\s*([\d.]+).*?Скорость.*?:\s*([\d.]+)")
start_time = time.time()

try:
    while (time.time() - start_time) < DURATION_SEC:
        # Вычитываем все накопившиеся в буфере строки
        while ser.in_waiting > 0:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if not line:
                continue

            match = pattern.search(line)
            if match:
                t_flight = float(match.group(1))
                speed = float(match.group(2))
                current_t = round(time.time() - start_time, 2)
                now_str = datetime.now().strftime('%H:%M:%S')

                time_elapsed.append(current_t)
                flight_times.append(t_flight)
                sound_speeds.append(speed)

                csv_writer.writerow([now_str, current_t, t_flight, speed])
                csv_file.flush()

                remaining = max(0, int(DURATION_SEC - current_t))
                print(f"[{now_str}] Прошло: {current_t:6.1f} с (осталось {remaining:3d} с) | "
                      f"Время пролета: {t_flight:6.1f} мкс | Скорость: {speed:6.1f} м/с")

        # Пауза 0.5 секунды между проверками порта
        time.sleep(0.5)

    print("\nВремя эксперимента (10 минут) истекло! Строю графики...")

except KeyboardInterrupt:
    print("\nСбор данных остановлен вручную (Ctrl+C). Строю графики по собранным точкам...")

finally:
    ser.close()
    csv_file.close()

# --- ПОСТРОЕНИЕ ИТОГОВЫХ ГРАФИКОВ ---
if len(time_elapsed) > 0:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    fig.canvas.manager.set_window_title('Результаты измерения скорости звука (10 мин)')

    # График 1: Время пролета от времени
    ax1.plot(time_elapsed, flight_times, color='#1f77b4', marker='o', markersize=3, linewidth=1.2)
    ax1.set_ylabel('Время пролета (мкс)', fontsize=11)
    ax1.set_title('Зависимость времени пролета и скорости звука от времени (10 минут)', fontsize=13)
    ax1.grid(True, linestyle='--', alpha=0.6)

    # График 2: Скорость звука от времени
    ax2.plot(time_elapsed, sound_speeds, color='#d62728', marker='o', markersize=3, linewidth=1.2)
    ax2.set_xlabel('Время эксперимента (сек)', fontsize=11)
    ax2.set_ylabel('Скорость звука (м/с)', fontsize=11)
    ax2.grid(True, linestyle='--', alpha=0.6)

    plt.tight_layout()
    plt.savefig(PNG_FILENAME, dpi=200)  # Автосохранение картинки на диск
    print(f"Графики сохранены в файл: {PNG_FILENAME}")
    plt.show()
else:
    print("Не получено ни одной корректной строки от Arduino для построения графика.")
