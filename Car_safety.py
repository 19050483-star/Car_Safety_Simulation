import numpy as np
import matplotlib.pyplot as plt
import os
import subprocess
import platform
from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
from moviepy.config import change_settings

# ImageMagick path setting (for Windows)
change_settings({
    "IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"
})

# -------------------------------
# Physics calculation function
# -------------------------------
def calculate_physics(mass, speed_kmh, seatbelt):
    g = 9.8
    speed_ms = speed_kmh * 1000 / 3600
    impulse = mass * speed_ms

    # Collision time
    t_collision = 0.2 if seatbelt else 0.05

    # Movement time before collision (for animation)
    t_move = 0.01 if seatbelt else 0.5 / speed_ms

    # Maximum force (quadratic model)
    F_max = 1.5 * impulse / t_collision

    # G-force
    G_force = F_max / (mass * g)

    # Survival status
    status = "Survive" if G_force <= 9 else "Dead"

    return {
        "v": speed_ms,
        "impulse": impulse,
        "F_max": F_max,
        "G": G_force,
        "status": status,
        "t_collision": t_collision,
        "t_move": t_move
    }

# -------------------------------
# Graph display function
# -------------------------------
def plot_force_graph(F_max, t_collision, t_move):
    t = np.linspace(t_move, t_move + t_collision, 200)
    center = t_move + t_collision / 2
    F_t = F_max * (1 - ((t - center) / (t_collision / 2))**2)

    plt.figure(figsize=(6, 4))
    plt.plot(t, F_t, color="darkred", lw=2)
    plt.title("Impulse Graph")
    plt.xlabel("Time [s]")
    plt.ylabel("Force [N]")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# -------------------------------
# OS-based video playback
# -------------------------------
def play_video(output_path):
    try:
        if os.name == 'nt':  # Windows
            os.startfile(output_path)
        elif platform.system() == 'Darwin':  # macOS
            subprocess.run(['open', output_path])
        else:  # Linux
            subprocess.run(['xdg-open', output_path])
    except Exception as e:
        print(f"Could not play video: {e}")

# -------------------------------
# Video overlay function
# -------------------------------
def overlay_text_on_video(video_path, output_path, text, start_time, duration, speed_factor):
    clip = VideoFileClip(video_path)
    clip = clip.fx(lambda c: c.speedx(speed_factor))

    txt = TextClip(text, fontsize=40, color='red', font='Arial-Bold')
    txt = txt.set_position(("center", "bottom")).set_start(start_time).set_duration(duration)

    final = CompositeVideoClip([clip, txt])
    final.write_videofile(output_path, codec="libx264")

    play_video(output_path)

# -------------------------------
# Main
# -------------------------------
if __name__ == "__main__":
    # Input
    mass = float(input("Person's weight (kg): "))
    speed_kmh = float(input("Last speed (km/h): "))
    seatbelt = input("Seatbelt included? (yes/no): ").lower().startswith("y")

    # Calculation
    result = calculate_physics(mass, speed_kmh, seatbelt)

    # Console output
    print("\n--- Simulation Results ---")
    print(f"Impulse       : {result['impulse']:.2f} N·s")
    print(f"Max Force     : {result['F_max']:.2f} N")
    print(f"G-Force       : {result['G']:.2f} G")
    print(f"Impact Time   : {result['t_collision']:.2f} s")
    print(f"Move Time     : {result['t_move']:.3f} s")
    print(f"Survival      : {result['status']}")

    # Video file selection
    video_path = r"C:\Users\yukum\Downloads\car safety seat belt.mp4" if seatbelt else r"C:\Users\yukum\Downloads\Car safety no belt.mp4"
    output_path = "output_simulation.mp4"

    # Text overlay (Impulse and Max Force only)
    text = (
        f"Impulse: {result['impulse']:.2f} N·s\n"
        f"Max Force: {result['F_max']:.2f} N"
    )

    # Playback speed and text timing
    if seatbelt:
        speed_factor = 1.2
        start_time = 7
        duration = 3
    else:
        speed_factor = 0.06 / result["t_move"]
        start_time = 1
        duration = 3

    # Video processing
    overlay_text_on_video(video_path, output_path, text, start_time, duration, speed_factor)

    # Graph display
    plot_force_graph(result["F_max"], result["t_collision"], result["t_move"])