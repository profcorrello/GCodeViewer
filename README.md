# GCODE Viewer

This is a fork of the original PyNC Viewer PRO. This is a highly customized version that is primarily focused on GCODE visualization and simulation. The main goal is to provide a streamlined, user-friendly interface for viewing and analyzing GCODE files targeted towards laser burning operations with custom generated GCODE.

Many thanks to the original PyNC Viewer PRO team for their work. 

# PyNC Viewer PRO 🚀

A modern, open-source **G-Code Viewer and Simulator** for CNC machines, written in Python.
Designed for engineers, machinists, and hobbyists who need a fast, lightweight tool to visualize, analyze, and edit G-Code data with professional depth.

<img width="1399" height="877" alt="image" src="https://github.com/user-attachments/assets/b792a498-2354-4af3-ab07-64a0860cb7f7" />

## ✨ Key Features (Functionality Reflecting `pync_viewer_app.py`)

The application is structured around modular components for a comprehensive viewing experience:

### ⚙️ Core Simulation & Visualization
*   **Real-time 3D OpenGL Rendering:** Visualize G-Code movements with smooth Pan/Zoom/Rotate capabilities within the main window.
*   **Animation Playback:** Control playback via Play/Pause controls and an adjustable speed slider (`on_slider_move`).
*   **Digital Readout (DRO) Panel:** Live, real-time display of current XYZ coordinates during simulation updates.

### 🔬 Advanced Analysis & Scanning
The viewer includes sophisticated analytical tools:
*   **Smart Scan Simulation:** Automated detection of potential machining errors such as rapid tool movements into material, missing feed rate definitions, and tool path discrepancies (`run_smart_scan`).
*   **G-Code Processing:** The core logic processes raw G-code lines, allowing for advanced checks and data transformations.

### 🔧 Editor & Data Manipulation (Advanced Editing)
A robust editor panel provides extensive control over the G-Code source:
*   **Line Management:** Functionality to remove line numbers or renumber entire files (`remove_line_numbers`, `renumber_advanced`).
*   **Transformations:** Apply spatial transformations like Mirroring, Scaling, Shifting coordinates, and Axis Swapping.
*   **File I/O:** Open and Save functionality with dedicated methods for loading data from external file paths.

### 🔩 Tool Management & Settings
The application incorporates full management dialogs:
*   **Tool Library:** Manage multiple tool definitions (T1, T2...), including custom diameter settings (`add_tool`, `del_tool`).
*   **Settings Configuration:** Comprehensive settings panel to control behaviors such as coordinate system limits and scale factors.

### 📐 Data Exchange & Export
*   **DXF/CAD Export:** Ability to reverse engineer G-Code paths back into industry-standard DXF drawings (`export_dxf`) for CAD tools.

## 📦 Installation & Usage

*(Installation instructions remain the same, assuming external dependencies are handled.)*

### Option 1: Download EXE (Windows)
Go to the **[Releases](../../releases)** page and download the latest `.exe`. No installation required.

### Option 2: Run from Source
1.  Install Python 3.x
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Run the app:
    ```bash
    python main.py
    ```

## 🛠 Tech Stack

- **Language:** Python 3.10+
- **GUI:** PySide6 (Qt)
- **Graphics:** PyOpenGL
- **Export:** ezdxf

## 🤝 Contributing

Feel free to fork this repository and submit Pull Requests.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Enjoying the tool?** [☕ Buy me a Coffee](https://buymeacoffee.com/mycodes21)
