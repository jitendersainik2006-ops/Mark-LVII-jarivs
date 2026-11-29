/**
 * dashboard/static/avatar_engine.js — 11-State Real-Time Expressive Avatar Canvas Renderer
 * J.A.R.V.I.S. MARK LVII
 *
 * Renders Cyber Siren (Feminine), Futuristic Sentinel (Masculine), Holographic Arc, and Custom avatars
 * with real-time lip synchronization, eye blinking, pupil dilation, brow tilt, and smooth transitions
 * across 11 affective states:
 * IDLE, LISTENING, THINKING, SPEAKING, HAPPY, CONCERNED, SURPRISED, ALERT, CONFUSED, CELEBRATING, EMPATHETIC.
 */

class AvatarEngine {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext('2d');

    // Configuration & State
    this.avatarId = 'female_cyber_siren'; // female_cyber_siren, male_futuristic_sentinel, holographic_wireframe, custom
    this.state = 'idle'; // one of the 11 states
    this.audioLevel = 0.0;
    this.customImage = null;

    // Facial parameters (current & target for smooth interpolation)
    this.params = {
      eyeOpenness: 1.0,
      browTilt: 0.0,
      mouthSmile: 0.15,
      mouthAperture: 0.0,
      pupilDilation: 1.0,
      auraColor: '#00f3ff',
      pulseHz: 0.8
    };

    this.targetParams = Object.assign({}, this.params);

    // Blinking logic
    this.lastBlinkTime = performance.now();
    this.nextBlinkInterval = 3500 + Math.random() * 2500;
    this.isBlinking = false;
    this.blinkProgress = 0;

    // Animation loop & performance tracking
    this.lastFrameTime = performance.now();
    this.particles = [];
    this.initParticles(36);
    this.isRunning = false;

    // Resize canvas to display size
    this.resize();
    window.addEventListener('resize', () => this.resize());

    // Start render loop
    this.start();
  }

  initParticles(count) {
    this.particles = [];
    for (let i = 0; i < count; i++) {
      this.particles.push({
        angle: (i / count) * Math.PI * 2,
        distance: 70 + Math.random() * 45,
        speed: 0.3 + Math.random() * 0.7,
        size: 1.5 + Math.random() * 2.5,
        opacity: 0.2 + Math.random() * 0.6
      });
    }
  }

  resize() {
    if (!this.canvas) return;
    const rect = this.canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    this.canvas.width = (rect.width || 280) * dpr;
    this.canvas.height = (rect.height || 280) * dpr;
    this.ctx.scale(dpr, dpr);
    this.width = rect.width || 280;
    this.height = rect.height || 280;
  }

  setState(stateName, serverParams = null) {
    this.state = stateName.toLowerCase();
    const stateProfiles = {
      idle:        { browTilt: 0.0,   mouthSmile: 0.15,  mouthAperture: 0.0,  pupilDilation: 1.0,  auraColor: '#00f3ff', pulseHz: 0.8 },
      listening:   { browTilt: 0.1,   mouthSmile: 0.2,   mouthAperture: 0.05, pupilDilation: 1.15, auraColor: '#00e5ff', pulseHz: 1.6 },
      thinking:    { browTilt: -0.15, mouthSmile: 0.0,   mouthAperture: 0.0,  pupilDilation: 0.95, auraColor: '#a855f7', pulseHz: 2.2 },
      speaking:    { browTilt: 0.1,   mouthSmile: 0.25,  mouthAperture: 0.45, pupilDilation: 1.05, auraColor: '#38bdf8', pulseHz: 2.0 },
      happy:       { browTilt: 0.25,  mouthSmile: 0.8,   mouthAperture: 0.15, pupilDilation: 1.2,  auraColor: '#22c55e', pulseHz: 1.8 },
      concerned:   { browTilt: -0.45, mouthSmile: -0.35, mouthAperture: 0.05, pupilDilation: 1.0,  auraColor: '#f59e0b', pulseHz: 1.2 },
      surprised:   { browTilt: 0.6,   mouthSmile: 0.1,   mouthAperture: 0.45, pupilDilation: 1.25, auraColor: '#ec4899', pulseHz: 2.5 },
      alert:       { browTilt: -0.3,  mouthSmile: -0.1,  mouthAperture: 0.0,  pupilDilation: 0.85, auraColor: '#ef4444', pulseHz: 3.0 },
      confused:    { browTilt: -0.25, mouthSmile: -0.15, mouthAperture: 0.1,  pupilDilation: 1.05, auraColor: '#eab308', pulseHz: 1.4 },
      celebrating: { browTilt: 0.35,  mouthSmile: 0.9,   mouthAperture: 0.4,  pupilDilation: 1.25, auraColor: '#e0e7ff', pulseHz: 3.2 },
      empathetic:  { browTilt: -0.15, mouthSmile: 0.4,   mouthAperture: 0.05, pupilDilation: 1.15, auraColor: '#c084fc', pulseHz: 1.0 }
    };

    const target = serverParams || stateProfiles[this.state] || stateProfiles.idle;
    Object.assign(this.targetParams, target);
  }

  setAvatarPreset(presetId, customUrl = null) {
    this.avatarId = presetId;
    if (presetId === 'custom' && customUrl) {
      this.customImage = new Image();
      this.customImage.src = customUrl;
    }
  }

  setAudioLevel(level) {
    this.audioLevel = Math.max(0, Math.min(1, level));
    if (this.audioLevel > 0.05 && this.state !== 'speaking') {
      // Dynamic speech modulation
      this.targetParams.mouthAperture = Math.min(0.85, 0.2 + this.audioLevel * 0.7);
    }
  }

  update(now, dt) {
    // Smooth lerp towards target parameters
    const lerpRate = Math.min(1.0, dt * 6.0);
    for (let key in this.targetParams) {
      if (typeof this.params[key] === 'number') {
        this.params[key] += (this.targetParams[key] - this.params[key]) * lerpRate;
      } else {
        this.params[key] = this.targetParams[key];
      }
    }

    // Dynamic lip-sync modulation when speaking
    if (this.state === 'speaking') {
      const liveAperture = 0.25 + (Math.sin(now * 0.015) * 0.2 + 0.2) + (this.audioLevel * 0.5);
      this.params.mouthAperture = Math.max(0.1, Math.min(0.9, liveAperture));
    }

    // Natural blinking logic
    if (!this.isBlinking && (now - this.lastBlinkTime) > this.nextBlinkInterval) {
      this.isBlinking = true;
      this.blinkProgress = 0;
      this.lastBlinkTime = now;
      this.nextBlinkInterval = 3000 + Math.random() * 3000;
    }

    if (this.isBlinking) {
      this.blinkProgress += dt * 7.5; // ~130ms blink duration
      if (this.blinkProgress >= Math.PI) {
        this.isBlinking = false;
        this.params.eyeOpenness = 1.0;
      } else {
        this.params.eyeOpenness = Math.max(0.05, Math.cos(this.blinkProgress * 0.5));
      }
    }

    // Particle orbital rotation
    for (let p of this.particles) {
      p.angle += p.speed * dt * (this.params.pulseHz * 0.5);
    }
  }

  render(now) {
    const ctx = this.ctx;
    if (!ctx) return;
    const w = this.width;
    const h = this.height;
    const cx = w / 2;
    const cy = h / 2;

    ctx.clearRect(0, 0, w, h);

    // 1. Draw outer glowing aura and orbital particles
    const pulse = Math.sin(now * 0.003 * this.params.pulseHz) * 6;
    const auraRad = Math.min(w, h) * 0.42 + pulse;

    const grad = ctx.createRadialGradient(cx, cy, auraRad * 0.5, cx, cy, auraRad);
    grad.addColorStop(0, 'rgba(0, 0, 0, 0)');
    grad.addColorStop(0.8, this.hexToRgba(this.params.auraColor, 0.15));
    grad.addColorStop(1, this.hexToRgba(this.params.auraColor, 0.0));

    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(cx, cy, auraRad, 0, Math.PI * 2);
    ctx.fill();

    // Orbital particles
    ctx.save();
    for (let p of this.particles) {
      const px = cx + Math.cos(p.angle) * (p.distance + pulse * 0.5);
      const py = cy + Math.sin(p.angle) * (p.distance + pulse * 0.5);
      ctx.fillStyle = this.hexToRgba(this.params.auraColor, p.opacity);
      ctx.beginPath();
      ctx.arc(px, py, p.size, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();

    // 2. Render Avatar Mode
    if (this.avatarId === 'custom' && this.customImage && this.customImage.complete) {
      this.renderCustomPhoto(cx, cy, auraRad * 0.75);
    } else if (this.avatarId === 'male_futuristic_sentinel') {
      this.renderFuturisticSentinel(cx, cy, auraRad * 0.7);
    } else if (this.avatarId === 'holographic_wireframe') {
      this.renderHolographicArc(cx, cy, auraRad * 0.7);
    } else {
      // Default: Cyber Siren (Feminine)
      this.renderCyberSiren(cx, cy, auraRad * 0.7);
    }
  }

  renderCyberSiren(cx, cy, radius) {
    const ctx = this.ctx;
    const color = this.params.auraColor;
    const eyeH = 14 * this.params.eyeOpenness;
    const eyeW = 18;
    const eyeSpacing = 28;
    const browTilt = this.params.browTilt * 6;
    const smile = this.params.mouthSmile * 12;
    const aperture = this.params.mouthAperture * 16;

    ctx.save();

    // Outer cyber silhouette (elegant rounded hexagon)
    ctx.strokeStyle = this.hexToRgba(color, 0.6);
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    for (let i = 0; i < 6; i++) {
      const angle = (i / 6) * Math.PI * 2 - Math.PI / 6;
      const x = cx + Math.cos(angle) * (radius * 0.95);
      const y = cy + Math.sin(angle) * (radius * 0.95);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.closePath();
    ctx.stroke();

    // Inner holographic core
    const coreGrad = ctx.createRadialGradient(cx, cy, 10, cx, cy, radius * 0.85);
    coreGrad.addColorStop(0, this.hexToRgba(color, 0.25));
    coreGrad.addColorStop(1, 'rgba(10, 15, 29, 0.85)');
    ctx.fillStyle = coreGrad;
    ctx.fill();

    // Eyes: Cyber almonds with glowing pupils
    const drawEye = (x, isRight) => {
      ctx.save();
      ctx.translate(x, cy - 14);

      // Eye contour
      ctx.strokeStyle = color;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.ellipse(0, 0, eyeW, Math.max(1, eyeH), 0, 0, Math.PI * 2);
      ctx.stroke();

      // Pupil
      if (eyeH > 3) {
        ctx.fillStyle = '#ffffff';
        ctx.shadowColor = color;
        ctx.shadowBlur = 8;
        ctx.beginPath();
        ctx.arc(0, 0, 4.5 * this.params.pupilDilation, 0, Math.PI * 2);
        ctx.fill();
      }

      // Eyebrow
      ctx.strokeStyle = this.hexToRgba(color, 0.85);
      ctx.lineWidth = 2;
      ctx.beginPath();
      const tilt = isRight ? -browTilt : browTilt;
      ctx.moveTo(-eyeW * 0.8, -eyeH - 8 - tilt);
      ctx.quadraticCurveTo(0, -eyeH - 12, eyeW * 0.8, -eyeH - 8 + tilt);
      ctx.stroke();

      ctx.restore();
    };

    drawEye(cx - eyeSpacing, false);
    drawEye(cx + eyeSpacing, true);

    // Mouth: Friendly smiling curve with dynamic aperture
    ctx.save();
    ctx.translate(cx, cy + 28);
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(-20, -smile * 0.2);
    ctx.quadraticCurveTo(0, smile + aperture * 0.5, 20, -smile * 0.2);

    if (aperture > 2) {
      // Lower lip curve
      ctx.quadraticCurveTo(0, smile + aperture, -20, -smile * 0.2);
      ctx.fillStyle = this.hexToRgba(color, 0.3);
      ctx.fill();
    }
    ctx.stroke();
    ctx.restore();

    // Subtle audio status badge
    ctx.restore();
  }

  renderFuturisticSentinel(cx, cy, radius) {
    const ctx = this.ctx;
    const color = this.params.auraColor;
    const smile = this.params.mouthSmile * 8;
    const aperture = this.params.mouthAperture * 14;

    ctx.save();

    // Geometric shield head
    ctx.strokeStyle = this.hexToRgba(color, 0.8);
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    ctx.moveTo(cx - radius * 0.65, cy - radius * 0.5);
    ctx.lineTo(cx + radius * 0.65, cy - radius * 0.5);
    ctx.lineTo(cx + radius * 0.75, cy + radius * 0.2);
    ctx.lineTo(cx, cy + radius * 0.9);
    ctx.lineTo(cx - radius * 0.75, cy + radius * 0.2);
    ctx.closePath();
    ctx.stroke();

    // Visor bar with dual laser apertures
    const visorY = cy - 12;
    ctx.fillStyle = this.hexToRgba(color, 0.2);
    ctx.fillRect(cx - radius * 0.55, visorY - 8, radius * 1.1, 16);
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.8;
    ctx.strokeRect(cx - radius * 0.55, visorY - 8, radius * 1.1, 16);

    // Eye slits
    const eyeH = Math.max(1, 4 * this.params.eyeOpenness);
    ctx.fillStyle = '#ffffff';
    ctx.shadowColor = color;
    ctx.shadowBlur = 10;
    ctx.fillRect(cx - 36, visorY - eyeH / 2, 22, eyeH);
    ctx.fillRect(cx + 14, visorY - eyeH / 2, 22, eyeH);

    // Sharp geometric mouth
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(cx - 22, cy + 34);
    ctx.lineTo(cx, cy + 34 + smile + aperture);
    ctx.lineTo(cx + 22, cy + 34);
    ctx.stroke();

    ctx.restore();
  }

  renderHolographicArc(cx, cy, radius) {
    const ctx = this.ctx;
    const color = this.params.auraColor;

    ctx.save();
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;

    // Arc reactor concentric rings
    for (let r = 20; r <= radius; r += 22) {
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.strokeStyle = this.hexToRgba(color, 0.4 + (r / radius) * 0.4);
      ctx.stroke();
    }

    // Core pulsing reactor
    ctx.fillStyle = '#ffffff';
    ctx.shadowColor = color;
    ctx.shadowBlur = 16;
    ctx.beginPath();
    ctx.arc(cx, cy, 14 * this.params.pupilDilation, 0, Math.PI * 2);
    ctx.fill();

    // 10 radial power lines
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * Math.PI * 2;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * 20, cy + Math.sin(a) * 20);
      ctx.lineTo(cx + Math.cos(a) * (radius * 0.9), cy + Math.sin(a) * (radius * 0.9));
      ctx.strokeStyle = this.hexToRgba(color, 0.35);
      ctx.stroke();
    }

    ctx.restore();
  }

  renderCustomPhoto(cx, cy, radius) {
    const ctx = this.ctx;
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, radius * 0.85, 0, Math.PI * 2);
    ctx.clip();
    ctx.drawImage(this.customImage, cx - radius * 0.85, cy - radius * 0.85, radius * 1.7, radius * 1.7);
    ctx.restore();

    // Overlay glowing halo border
    ctx.save();
    ctx.strokeStyle = this.params.auraColor;
    ctx.lineWidth = 3;
    ctx.shadowColor = this.params.auraColor;
    ctx.shadowBlur = 12;
    ctx.beginPath();
    ctx.arc(cx, cy, radius * 0.85, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  hexToRgba(hex, alpha) {
    const clean = hex.replace('#', '');
    const num = parseInt(clean, 16);
    const r = (num >> 16) & 255;
    const g = (num >> 8) & 255;
    const b = num & 255;
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }

  start() {
    if (this.isRunning) return;
    this.isRunning = true;
    const loop = (time) => {
      if (!this.isRunning) return;
      const dt = Math.min(0.1, (time - this.lastFrameTime) / 1000);
      this.lastFrameTime = time;
      this.update(time, dt);
      this.render(time);
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }

  stop() {
    this.isRunning = false;
  }
}

// Global instance helper
window.AvatarEngine = AvatarEngine;
