# AI Agent Architecture Blueprint
### Procedural Facade & House Generation Plugin for Autodesk 3ds Max

---

## 1. Executive Summary & Design Philosophy
Building a direct text-to-3D asset pipeline inside production tools like Autodesk 3ds Max frequently introduces structural failures, including fragmented mesh topologies, unusable non-parametric outputs, and unaligned textures. 

This architectural blueprint defines a production-grade **Decoupled Client-Server Framework**. Rather than running multi-billion parameter diffusion pipelines natively inside the CAD environment, the plugin employs a hybrid system. It translates conversational design instructions into precise, deterministic procedural scripts executing natively via the 3ds Max kernel, ensuring the final outputs remain clean, grouped, and completely editable by graphic designers.

---

## 2. High-Level Architectural System
The architecture separates the processing system into two primary execution planes:

### A. The Client Side (3ds Max Workspace Embedded Environment)
Runs natively as an extendable workflow interface. Employs a **PySide6 (PyQt)** webview panel floating directly within the user interface. 
* It serializes active scene context, coordinates, and bounding meshes.
* Transmits them asynchronously to the server via WebSockets or high-performance REST APIs.
* Once calculations complete, the client processes raw parametric code inputs directly using the 3ds Max core automation layer via `pymxs`.

### B. The Orchestration Server (Python Centralized AI Brain)
A high-availability **FastAPI** application serving as the primary automation layer.
* Uses stateful orchestrators like **LangChain** or **LangGraph** to accept user commands.
* Calculates structural requirements and queries stylistic templates from Vector Stores.
* Translates structural choices into clean geometric layouts or procedural instructions.

┌─────────────────────────────────┐           ┌──────────────────────────────────┐
│       3ds Max Client UI         │           │        AI Agent Backend          │
│ ┌─────────────────────────────┐ │  REST/    │ ┌──────────────────────────────┐ │
│ │ QT / PySide6 Webview Panel  │ │  Websocket│ │ FastAPI Server               │ │
│ └──────────────┬──────────────┘ │◄─────────►│ └──────────────┬───────────────┘ │
│                ▼                │           │                ▼                 │
│ ┌─────────────────────────────┐ │           │ ┌──────────────────────────────┐ │
│ │ Max Python API (pymxs)    │ │           │ │ LangChain / LangGraph Agent  │ │
│ └─────────────────────────────┘ │           │ └──────────────┬───────────────┘ │
└─────────────────────────────────┘           │                ▼                 │
│ ┌──────────────────────────────┐ │
│ │ LLM (JSON Layout Generator)  │ │
│ └──────────────────────────────┘ │


---

## 3. The Dual AI Generation Engine Layout
To successfully automate facade and residential layout design, the server separates operations into distinct geometric and aesthetic tracks:

### Engine A: The Structural Generator (LLM-to-Procedural Code)
Instead of treating 3D space as raw voxel maps, the system uses frontier Large Language Models (e.g., Claude 3.5 Sonnet, GPT-4o) configured as **Procedural Scripters**. 

The model inputs boundary constraints $B = (x_{min}, y_{min}, z_{min}) \rightarrow (x_{max}, y_{max}, z_{max})$ alongside the natural language query. The LLM outputs structured, deterministic JSON instructions or exact `pymxs` code chains. This ensures structural logic (such as window frame distributions and floor heights) adheres perfectly to standard linear subdivisions without mesh distortion.

### Engine B: The Material & Look Development Engine (ComfyUI API)
Once the solid mesh geometries are generated, the plugin initiates an automated viewport snapshot or render pass. This projection canvas is piped directly into a background **Stable Diffusion + ControlNet (Depth/Normals)** workflow running via a headless ComfyUI server. 

The model applies high-fidelity textures, wood grain panels, or concrete variants mapped seamlessly across perspective angles. An external imaging filter extracts individual PBR maps (Diffuse, Normal, Roughness) and passes them back to the client for automated multi-channel material compilation.

---

## 4. Core Technical Stack & Libraries

| Layer | Technology / Framework | Primary Operational Function |
| :--- | :--- | :--- |
| **Client API** | `pymxs` / MaxScript Hooks | Low-level geometry slicing, primitive creation, material network generation. |
| **UI Component** | PySide6 / PyQt5 | Native QT panel docking inside 3ds Max viewports for user prompts. |
| **Agent Runtime** | LangGraph / LangChain | State machines to handle multi-step tasks (Measure $\rightarrow$ Structural Layout $\rightarrow$ Materialize). |
| **Texture Suite** | ComfyUI API (Stable Diffusion) | Context-aware visual asset synthesis and procedural material baking. |
| **Parametric Hook** | iToo RailClone API | Exposing spline-driven structural arrays directly to AI control mechanisms. |

---

## 5. Dynamic Step-by-Step Execution Lifecycle

1. **Viewport Serialization (Client):** The designer clicks a wall plane. The plugin instantly reads its boundary data, coordinate alignments, and base system units via `pymxs` and ships it over the API network.
2. **Stateful Plan Mapping (Server):** The LangGraph orchestrator processes the natural language string, reviews historical modifications, and calculates structural interval gaps based on bounding conditions.
3. **Intent Translation (LLM Engine):** The reasoning engine translates architectural design patterns into structured geometric instructions, providing clean execution logic for edge treatments, paneling splines, or asset placements.
4. **Parametric Mesh Synthesis (Client Core):** The 3ds Max instance consumes the script inputs locally. It injects editable modifiers onto the modifier stack, preserving a completely clean, user-adjustable history hierarchy.

---

## 6. Production Implementation Reference Code

The following Python script illustrates how the client-side plugin hooks into the 3ds Max `pymxs` environment to dynamically split a facade face and assign individual material IDs based on incoming JSON structural directives from the server:

```python
import pymxs
import json

def apply_ai_facade_transform(json_payload):
    # Parse structured geometric coordinates provided by the AI Agent backend
    data = json.loads(json_payload)
    facade_height = data.get("facade_height", 300.0)
    panel_count = data.get("panel_subdivisions", 4)
    
    # Access 3ds Max runtime commands
    rt = pymxs.runtime
    
    # Create the base facade structure as a parametric plane
    facade_mesh = rt.plane(length=facade_height, width=500.0, lengthsegs=panel_count, widthsegs=1)
    facade_mesh.name = "AI_Generated_Facade_Base"
    
    # Convert to an Editable Poly structure to allow component-level manipulation
    rt.convertTo(facade_mesh, rt.Editable_Poly)
    
    # Procedurally cycle through polygons and apply distinct material IDs for texture assignment
    for face_idx in range(1, panel_count + 1):
        # Set alternating Material IDs for concrete and wood layout panels
        mat_id = 1 if face_idx % 2 == 0 else 2
        rt.polyOp.setFaceMatID(facade_mesh, face_idx, mat_id)
        
        # Extrude specific facade bands to create depth and structural shading accents
        if mat_id == 2:
            rt.polyOp.extrudeFaces(facade_mesh, [face_idx], 12.5)
            
    # Refresh viewports to show immediate geometric alterations
    rt.redrawViews()
    print("[AI AGENT SUCCESS] Procedural facade geometry compiled dynamically.")

# Example payload simulated from the FastAPI Agent backend server
sample_ai_response = '{"facade_height": 350.0, "panel_subdivisions": 6}'
apply_ai_facade_transform(sample_ai_response)