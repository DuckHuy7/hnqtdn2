import json

import streamlit as st


def _safe_json(value: object) -> str:
    return (
        json.dumps(value, ensure_ascii=False, default=str)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
    )


def _agent_color(value: object) -> str:
    if isinstance(value, str) and value.startswith("#"):
        return value
    try:
        return f"#{int(value):06x}"[-7:]
    except (TypeError, ValueError):
        return "#3b82f6"


def render_3d_office(
    agents_state: list,
    active_index: int = -1,
    current_client_brief: dict = None,
    height: int = 740,
    is_meeting: bool = False,
    meeting_turns: list = None,
    turn_duration_ms: int = 3400,
):
    """Render the interactive Three.js office inside a Streamlit component."""
    agents = [
        {
            "person_name": str(agent.get("person_name", "Nhân sự")),
            "dept_name": str(agent.get("dept_name", "Phòng ban")),
            "short_status": str(agent.get("short_status", "Sẵn sàng")),
            "color": _agent_color(agent.get("color", 0x3B82F6)),
        }
        for agent in agents_state
    ]
    turns = [
        {
            "speaker_idx": turn.get("speaker_idx", turn.get("agentIndex", 0)),
            "speaker_name": str(turn.get("speaker_name", turn.get("speakerName", "Nhân sự"))),
            "role": str(turn.get("role", "")),
            "speech": str(turn.get("speech", "")),
        }
        for turn in (meeting_turns or [])
    ]
    brief = current_client_brief or {}
    project = str(brief.get("client") or brief.get("topic") or "Không gian làm việc NEXUS AI")[:120]
    payload = {
        "agents": agents,
        "turns": turns,
        "project": project,
        "activeIndex": active_index,
        "isMeeting": bool(is_meeting and turns),
        "turnDuration": max(1200, int(turn_duration_ms)),
    }

    html_code = """
<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    * { box-sizing: border-box; }
    html, body, #office { width: 100%; height: 100%; margin: 0; overflow: hidden; }
    body {
      color: #e2e8f0;
      background: #0b1120;
      font: 13px "Segoe UI", Arial, sans-serif;
    }
    #office { position: relative; min-height: 420px; }
    #scene { position: absolute; inset: 0; }
    #scene canvas { display: block; width: 100%; height: 100%; }
    .panel {
      position: absolute;
      z-index: 2;
      background: rgba(15, 23, 42, .9);
      border: 1px solid rgba(148, 163, 184, .22);
      border-radius: 12px;
      box-shadow: 0 12px 30px rgba(0, 0, 0, .35);
      backdrop-filter: blur(10px);
    }
    #brand { top: 14px; left: 14px; padding: 12px 15px; max-width: min(390px, calc(100% - 28px)); }
    #brand strong { display: block; color: #38bdf8; font-size: 15px; letter-spacing: .03em; }
    #project { margin-top: 5px; color: #cbd5e1; font-size: 11px; overflow-wrap: anywhere; }
    #status { margin-top: 8px; color: #6ee7b7; font-size: 11px; font-weight: 700; }
    #roster {
      top: 100px; left: 14px; bottom: 14px; width: 250px;
      padding: 11px; overflow-y: auto;
    }
    #roster h3 { margin: 0 0 9px; color: #7dd3fc; font-size: 11px; letter-spacing: .08em; }
    .agent {
      display: block; width: 100%; margin: 0 0 5px; padding: 8px 9px;
      text-align: left; color: #e2e8f0; cursor: pointer;
      background: rgba(30, 41, 59, .8); border: 1px solid rgba(148, 163, 184, .12);
      border-radius: 8px;
    }
    .agent.active { border-color: #38bdf8; background: rgba(14, 116, 144, .32); }
    .agent-name { display: block; font-weight: 700; }
    .agent-meta { display: block; margin-top: 3px; color: #94a3b8; font-size: 10px; }
    #meeting {
      display: none; right: 14px; top: 14px; width: min(330px, calc(100% - 28px));
      max-height: 45%; padding: 12px; overflow-y: auto;
    }
    #meeting.visible { display: block; }
    #speaker { color: #fbbf24; font-weight: 700; }
    #speech { margin-top: 7px; color: #e2e8f0; line-height: 1.5; overflow-wrap: anywhere; }
    #hint {
      position: absolute; z-index: 2; right: 14px; bottom: 12px;
      color: #94a3b8; font-size: 10px; text-shadow: 0 1px 5px #020617;
    }
    #error {
      display: none; position: absolute; z-index: 3; left: 50%; top: 50%;
      width: min(500px, calc(100% - 32px)); padding: 16px;
      transform: translate(-50%, -50%); color: #fecaca;
      background: rgba(69, 10, 10, .94); border: 1px solid #ef4444; border-radius: 10px;
    }
    @media (max-width: 700px) {
      #roster { width: 190px; }
      #meeting { max-height: 35%; }
    }
  </style>
</head>
<body>
  <main id="office">
    <div id="scene"></div>
    <header id="brand" class="panel">
      <strong>NEXUS AI · VĂN PHÒNG 3D</strong>
      <div id="project"></div>
      <div id="status"></div>
    </header>
    <aside id="roster" class="panel">
      <h3>ĐỘI NGŨ VĂN PHÒNG</h3>
      <div id="agents"></div>
    </aside>
    <section id="meeting" class="panel" aria-live="polite">
      <div id="speaker"></div>
      <div id="speech"></div>
    </section>
    <div id="hint">Kéo để xoay góc nhìn · Cuộn để phóng to</div>
    <div id="error" role="alert"></div>
  </main>
  <script type="module">
    const data = __OFFICE_DATA__;
    const sceneHost = document.getElementById("scene");
    const errorBox = document.getElementById("error");
    const statusBox = document.getElementById("status");
    const meetingBox = document.getElementById("meeting");
    const speakerBox = document.getElementById("speaker");
    const speechBox = document.getElementById("speech");
    document.getElementById("project").textContent = data.project;

    function showError(message) {
      errorBox.textContent = message;
      errorBox.style.display = "block";
      statusBox.textContent = "Không thể khởi tạo cảnh 3D";
      statusBox.style.color = "#fca5a5";
    }

    async function startOffice() {
      try {
        const THREE = await import("https://cdn.jsdelivr.net/npm/three@0.180.0/build/three.module.js");
        const scene = new THREE.Scene();
        scene.background = new THREE.Color("#0b1120");
        scene.fog = new THREE.Fog("#0b1120", 48, 105);

        const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 140);
        camera.position.set(31, 29, 39);
        const target = new THREE.Vector3(2, 0, 0);
        camera.lookAt(target);

        const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        renderer.outputColorSpace = THREE.SRGBColorSpace;
        renderer.domElement.tabIndex = 0;
        renderer.domElement.setAttribute(
          "aria-label",
          "Mô hình văn phòng 3D; dùng phím mũi tên để xoay và phím cộng, trừ để phóng to"
        );
        sceneHost.appendChild(renderer.domElement);

        scene.add(new THREE.HemisphereLight("#dbeafe", "#334155", 2.1));
        const keyLight = new THREE.DirectionalLight("#ffffff", 2.5);
        keyLight.position.set(-12, 28, 16);
        keyLight.castShadow = true;
        keyLight.shadow.mapSize.set(2048, 2048);
        scene.add(keyLight);

        function box(parent, size, position, color, roughness = 0.72) {
          const mesh = new THREE.Mesh(
            new THREE.BoxGeometry(size[0], size[1], size[2]),
            new THREE.MeshStandardMaterial({ color, roughness })
          );
          mesh.position.set(position[0], position[1], position[2]);
          mesh.castShadow = true;
          mesh.receiveShadow = true;
          parent.add(mesh);
          return mesh;
        }

        const floor = new THREE.Mesh(
          new THREE.PlaneGeometry(62, 42),
          new THREE.MeshStandardMaterial({ color: "#172033", roughness: 0.88 })
        );
        floor.rotation.x = -Math.PI / 2;
        floor.position.y = -0.08;
        floor.receiveShadow = true;
        scene.add(floor);
        const grid = new THREE.GridHelper(62, 31, "#31516b", "#25364c");
        grid.position.y = -0.045;
        scene.add(grid);

        const wallMaterial = new THREE.MeshStandardMaterial({
          color: "#1e293b", roughness: 0.9, transparent: true, opacity: 0.72
        });
        const backWall = new THREE.Mesh(new THREE.BoxGeometry(62, 2.8, 0.35), wallMaterial);
        backWall.position.set(0, 1.35, -20.5);
        scene.add(backWall);
        const sideWall = new THREE.Mesh(new THREE.BoxGeometry(0.35, 2.8, 42), wallMaterial);
        sideWall.position.set(-30.8, 1.35, 0);
        scene.add(sideWall);

        const deskSpots = data.agents.map((_, index) => {
          const column = index % 9;
          const row = Math.floor(index / 9);
          return new THREE.Vector3(-13.2 + column * 3.3, 0, -9 + row * 8);
        });

        deskSpots.forEach((spot, index) => {
          const desk = new THREE.Group();
          desk.position.copy(spot);
          scene.add(desk);
          box(desk, [2.35, 0.18, 1.25], [0, 1.12, 0], "#475569");
          for (const x of [-0.95, 0.95]) {
            for (const z of [-0.43, 0.43]) box(desk, [0.12, 1.05, 0.12], [x, 0.52, z], "#64748b");
          }
          box(desk, [0.95, 0.66, 0.12], [0, 1.58, -0.39], "#0f172a", 0.4);
          box(desk, [0.79, 0.5, 0.035], [0, 1.59, -0.31], data.agents[index].color, 0.35);
          box(desk, [0.8, 0.055, 0.34], [0, 1.24, 0.3], "#94a3b8");
          const chair = new THREE.Group();
          chair.position.set(0, 0, 1.05);
          desk.add(chair);
          const seat = new THREE.Mesh(
            new THREE.CylinderGeometry(0.37, 0.4, 0.13, 16),
            new THREE.MeshStandardMaterial({ color: "#334155", roughness: 0.7 })
          );
          seat.position.y = 0.62;
          seat.castShadow = true;
          chair.add(seat);
          box(chair, [0.65, 0.72, 0.12], [0, 1.03, 0.32], "#334155");
        });

        const meetingCenter = new THREE.Vector3(19, 0, 0);
        const meetingTable = new THREE.Mesh(
          new THREE.CylinderGeometry(3.1, 3.1, 0.38, 12),
          new THREE.MeshStandardMaterial({ color: "#0e7490", roughness: 0.48 })
        );
        meetingTable.position.set(meetingCenter.x, 1.06, meetingCenter.z);
        meetingTable.castShadow = true;
        scene.add(meetingTable);
        const tableLeg = new THREE.Mesh(
          new THREE.CylinderGeometry(0.55, 0.8, 1, 10),
          new THREE.MeshStandardMaterial({ color: "#155e75" })
        );
        tableLeg.position.set(meetingCenter.x, 0.5, meetingCenter.z);
        tableLeg.castShadow = true;
        scene.add(tableLeg);

        const people = data.agents.map((agent, index) => {
          const person = new THREE.Group();
          person.position.copy(deskSpots[index]);
          person.position.z += 1.65;
          scene.add(person);
          const baseColor = new THREE.Color(agent.color);
          const bodyMaterial = new THREE.MeshStandardMaterial({
            color: baseColor, roughness: 0.55, emissive: "#000000"
          });
          const body = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.48, 1.12, 10), bodyMaterial);
          body.position.y = 1.05;
          body.castShadow = true;
          person.add(body);
          const head = new THREE.Mesh(
            new THREE.SphereGeometry(0.3, 12, 10),
            new THREE.MeshStandardMaterial({ color: "#f1c7a5", roughness: 0.7 })
          );
          head.position.y = 1.83;
          head.castShadow = true;
          person.add(head);
          for (const side of [-1, 1]) {
            const leg = new THREE.Mesh(
              new THREE.CylinderGeometry(0.12, 0.15, 0.58, 8),
              new THREE.MeshStandardMaterial({ color: "#1e293b" })
            );
            leg.position.set(side * 0.19, 0.3, 0);
            leg.castShadow = true;
            person.add(leg);
          }
          return { group: person, bodyMaterial, baseColor, index };
        });

        const roster = document.getElementById("agents");
        const cards = people.map((person, index) => {
          const agent = data.agents[index];
          const card = document.createElement("button");
          card.type = "button";
          card.className = "agent";
          const name = document.createElement("span");
          name.className = "agent-name";
          name.textContent = agent.person_name;
          const meta = document.createElement("span");
          meta.className = "agent-meta";
          meta.textContent = agent.dept_name + " · " + agent.short_status;
          card.append(name, meta);
          card.addEventListener("click", () => setActive(index));
          roster.appendChild(card);
          return card;
        });

        let activeIndex = -1;
        function setActive(index) {
          if (index < 0 || index >= people.length) return;
          activeIndex = index;
          people.forEach((person, i) => {
            person.bodyMaterial.emissive.set(i === index ? "#0e7490" : "#000000");
            person.bodyMaterial.emissiveIntensity = i === index ? 0.7 : 0;
            cards[i].classList.toggle("active", i === index);
          });
        }

        let pointerDown = false;
        let lastX = 0;
        let lastY = 0;
        let azimuth = Math.atan2(camera.position.x - target.x, camera.position.z - target.z);
        let elevation = 0.55;
        let distance = camera.position.distanceTo(target);
        renderer.domElement.addEventListener("pointerdown", (event) => {
          pointerDown = true;
          lastX = event.clientX;
          lastY = event.clientY;
          renderer.domElement.setPointerCapture(event.pointerId);
        });
        renderer.domElement.addEventListener("pointerup", () => { pointerDown = false; });
        renderer.domElement.addEventListener("pointermove", (event) => {
          if (!pointerDown) return;
          azimuth -= (event.clientX - lastX) * 0.006;
          elevation = Math.max(0.18, Math.min(1.15, elevation + (event.clientY - lastY) * 0.004));
          lastX = event.clientX;
          lastY = event.clientY;
        });
        renderer.domElement.addEventListener("wheel", (event) => {
          distance = Math.max(25, Math.min(72, distance + event.deltaY * 0.035));
        }, { passive: true });
        renderer.domElement.addEventListener("keydown", (event) => {
          if (event.key === "ArrowLeft") azimuth -= 0.12;
          else if (event.key === "ArrowRight") azimuth += 0.12;
          else if (event.key === "ArrowUp") elevation = Math.min(1.15, elevation + 0.08);
          else if (event.key === "ArrowDown") elevation = Math.max(0.18, elevation - 0.08);
          else if (event.key === "+" || event.key === "=") distance = Math.max(25, distance - 2);
          else if (event.key === "-") distance = Math.min(72, distance + 2);
          else return;
          event.preventDefault();
        });

        function resize() {
          const width = Math.max(1, sceneHost.clientWidth);
          const height = Math.max(1, sceneHost.clientHeight);
          camera.aspect = width / height;
          camera.updateProjectionMatrix();
          renderer.setSize(width, height, false);
        }
        window.addEventListener("resize", resize);
        resize();

        const meetingTargets = people.map((_, index) => {
          const angle = (index / Math.max(people.length, 1)) * Math.PI * 2;
          return new THREE.Vector3(
            meetingCenter.x + Math.cos(angle) * 5.2,
            0,
            meetingCenter.z + Math.sin(angle) * 5.2
          );
        });
        const originalPositions = people.map((person) => person.group.position.clone());
        const moveGroup = (targets, duration, onComplete) => {
          const starts = people.map((person) => person.group.position.clone());
          const startTime = performance.now();
          function step(now) {
            const progress = Math.min(1, (now - startTime) / duration);
            const eased = progress * progress * (3 - 2 * progress);
            people.forEach((person, index) => {
              person.group.position.lerpVectors(starts[index], targets[index], eased);
              person.group.rotation.y += 0.015;
            });
            if (progress < 1) requestAnimationFrame(step);
            else if (onComplete) onComplete();
          }
          requestAnimationFrame(step);
        };

        if (data.isMeeting) {
          meetingBox.classList.add("visible");
          statusBox.textContent = "Đang tập hợp vào phòng họp";
          const meetingPositions = meetingTargets.map((position) => position.clone());
          moveGroup(meetingPositions, 3000, () => {
            let turnIndex = 0;
            const nextTurn = () => {
              if (turnIndex >= data.turns.length) {
                statusBox.textContent = "Cuộc họp hoàn tất · Đang trở về bàn làm việc";
                moveGroup(originalPositions, 3000, () => {
                  statusBox.textContent = "Đội ngũ đã trở về bàn làm việc";
                });
                return;
              }
              const turn = data.turns[turnIndex];
              const rawIndex = Number(turn.speaker_idx);
              const speakerIndex = Number.isInteger(rawIndex) && rawIndex >= 0 && rawIndex < people.length
                ? rawIndex : 0;
              setActive(speakerIndex);
              speakerBox.textContent = turn.speaker_name + (turn.role ? " · " + turn.role : "");
              speechBox.textContent = turn.speech;
              statusBox.textContent = "Đang họp · Lượt " + (turnIndex + 1) + "/" + data.turns.length;
              turnIndex += 1;
              window.setTimeout(nextTurn, data.turnDuration);
            };
            nextTurn();
          });
        } else {
          statusBox.textContent = "Đang hoạt động · " + people.length + " vị trí";
          setActive(data.activeIndex);
        }

        function animate() {
          requestAnimationFrame(animate);
          camera.position.set(
            target.x + Math.sin(azimuth) * Math.cos(elevation) * distance,
            target.y + Math.sin(elevation) * distance,
            target.z + Math.cos(azimuth) * Math.cos(elevation) * distance
          );
          camera.lookAt(target);
          renderer.render(scene, camera);
        }
        animate();
      } catch (error) {
        showError("Không tải hoặc khởi tạo được thư viện Three.js. Kiểm tra kết nối internet và khả năng hỗ trợ WebGL của trình duyệt. Chi tiết: " + error.message);
      }
    }

    startOffice();
  </script>
</body>
</html>
"""
    html_code = html_code.replace("__OFFICE_DATA__", _safe_json(payload))
    return st.iframe(
        html_code,
        height=height,
        tab_index=0,
        alt="Văn phòng 3D gồm các bàn làm việc, nhân sự và phòng họp NEXUS AI",
    )
