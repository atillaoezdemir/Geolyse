"use client";

/**
 * High-precision architectural vector line-art illustration of THWS Campus Würzburg (SHL).
 * Faithfully matches the real photograph:
 * - Left wing: 4-story glass curtain wall with integrated green louver panels, ground entrance and lit stairs.
 * - Center: Monumental outdoor staircase (Freitreppe) with central landing and upward light glow.
 * - Floating Canopy: Thin cantilevered concrete plane on slender pilotis, with pillar 3 reaching all the way down.
 * - Right wing: Two-story pavilion sitting on the flat courtyard, with strictly vertical mullions,
 *   flush architectural green panels on the upper floor, and illuminated open glass on the ground floor.
 */
export function ThwsCampusIllustration() {
  return (
    <svg
      viewBox="0 0 740 480"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className="h-auto w-full"
      aria-hidden="true"
      focusable="false"
    >
      <defs>
        {/* Warm ambient upward light glow on the central staircase */}
        <radialGradient id="thwsStairGlow" cx="340" cy="310" r="190" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#FFF0E4" stopOpacity="0.25" />
          <stop offset="50%" stopColor="#FFB180" stopOpacity="0.10" />
          <stop offset="100%" stopColor="#FFB180" stopOpacity="0" />
        </radialGradient>

        {/* Floating canopy concrete roof slab gradient */}
        <linearGradient id="thwsCanopyGrad" x1="200" y1="60" x2="600" y2="60" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#FFF0E4" stopOpacity="0.95" />
          <stop offset="45%" stopColor="#FFB180" stopOpacity="0.85" />
          <stop offset="100%" stopColor="#FFF0E4" stopOpacity="0.9" />
        </linearGradient>

        {/* THWS Authentic Green Enameled Panels / Louvers */}
        <linearGradient id="thwsGreenPanel" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#48BB78" stopOpacity="0.92" />
          <stop offset="50%" stopColor="#38A169" stopOpacity="0.95" />
          <stop offset="100%" stopColor="#22543D" stopOpacity="0.98" />
        </linearGradient>
      </defs>

      {/* ------------------------------------------------------------- */}
      {/* 1. ARCHITECTURAL BLUEPRINT OUTER FRAME & GROUND               */}
      {/* ------------------------------------------------------------- */}
      <rect
        x="24"
        y="24"
        width="692"
        height="432"
        rx="26"
        stroke="#FFB180"
        strokeOpacity="0.3"
        strokeWidth="2"
      />

      {/* Blueprint Header Label (Properly sized capsule badge with generous padding) */}
      <g>
        <rect
          x="44"
          y="33"
          width="136"
          height="18"
          rx="9"
          fill="#000000"
          fillOpacity="0.25"
          stroke="#FFB180"
          strokeOpacity="0.45"
          strokeWidth="1"
        />
        <text
          x="112"
          y="42"
          textAnchor="middle"
          dominantBaseline="central"
          fill="#FFF0E4"
          fillOpacity="0.95"
          fontSize="6.2"
          fontFamily="system-ui, -apple-system, sans-serif"
          fontWeight="700"
          letterSpacing="0.08em"
        >
          THWS CAMPUS WÜRZBURG · SHL
        </text>
      </g>

      {/* Flat Courtyard Horizontal Baseline (The entire campus sits on this level ground!) */}
      <line x1="36" y1="405" x2="704" y2="405" stroke="#FFB180" strokeOpacity="0.45" strokeWidth="2.5" strokeLinecap="round" />
      <line x1="60" y1="425" x2="680" y2="425" stroke="#FFB180" strokeOpacity="0.25" strokeWidth="1.5" strokeLinecap="round" />
      <line x1="90" y1="444" x2="650" y2="444" stroke="#FFB180" strokeOpacity="0.14" strokeWidth="1.5" strokeLinecap="round" />

      {/* Perspective Paving Joints across foreground courtyard */}
      {[
        [80, 405, 52, 444],
        [155, 405, 136, 444],
        [230, 405, 220, 444],
        [305, 405, 305, 444],
        [380, 405, 388, 444],
        [455, 405, 470, 444],
        [530, 405, 554, 444],
        [605, 405, 638, 444],
      ].map(([x1, y1, x2, y2], idx) => (
        <line
          key={`pave-${idx}`}
          x1={x1}
          y1={y1}
          x2={x2}
          y2={y2}
          stroke="#FFB180"
          strokeOpacity="0.18"
          strokeWidth="1.5"
          strokeDasharray="4 4"
        />
      ))}

      {/* Staircase Background Ambient Glow */}
      <circle cx="340" cy="300" r="180" fill="url(#thwsStairGlow)" />

      {/* Background Trees behind the open upper terrace (as seen in photo) */}
      <path
        d="M236 295 Q250 268 266 286 Q282 258 298 282 Q314 254 336 278 Q356 256 376 282 Q394 262 414 295"
        stroke="#FFB180"
        strokeOpacity="0.4"
        strokeWidth="1.5"
        strokeLinecap="round"
      />
      {/* Light pole on upper terrace */}
      <line x1="334" y1="285" x2="334" y2="238" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="1.5" />
      <circle cx="334" cy="236" r="2.5" fill="#FFF0E4" />

      {/* ============================================================= */}
      {/* 2. THE SOARING FLOATING CANOPY (Das Schwebende Flugdach)      */}
      {/* ============================================================= */}
      {/* Cantilevered Floating Concrete Roof Slab */}
      <polygon
        points="218,82 588,82 608,54 196,54"
        stroke="url(#thwsCanopyGrad)"
        strokeWidth="3.5"
        strokeLinejoin="round"
      />
      {/* Canopy Underside Soffit Depth Plate */}
      <polygon
        points="218,82 588,82 574,102 232,102"
        stroke="#8C2E0B"
        strokeWidth="2"
        strokeLinejoin="round"
      />
      <line x1="196" y1="54" x2="218" y2="82" stroke="#FFF0E4" strokeWidth="2.5" />
      <line x1="608" y1="54" x2="588" y2="82" stroke="#FFF0E4" strokeWidth="2.5" />

      {/* Slender Pilotis Supporting the Canopy */}
      {/* Column 1 (Left near terrace stairs) */}
      <line x1="244" y1="102" x2="244" y2="292" stroke="#FFF0E4" strokeOpacity="0.95" strokeWidth="3" />
      <line x1="248" y1="102" x2="248" y2="292" stroke="#792506" strokeWidth="1.5" />

      {/* Column 2 (Left intermediate column) */}
      <line x1="274" y1="102" x2="274" y2="292" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="2.5" />

      {/* Column 3 (Tall Main Pillar - extends down to courtyard level next to stairs) */}
      <line x1="376" y1="102" x2="376" y2="405" stroke="#FFF0E4" strokeOpacity="0.95" strokeWidth="3.5" strokeLinecap="round" />
      <line x1="380" y1="102" x2="380" y2="405" stroke="#8C2E0B" strokeWidth="1.5" strokeLinecap="round" />

      {/* Column 4 (Right stair landing column) */}
      <line x1="398" y1="102" x2="398" y2="292" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="2.5" />

      {/* Column 5 (Connects directly to the roof of the right wing, exactly like in photo!) */}
      <line x1="478" y1="102" x2="478" y2="188" stroke="#FFF0E4" strokeOpacity="0.85" strokeWidth="2.5" />

      {/* ============================================================= */}
      {/* 3. MONUMENTAL CENTRAL STAIRCASE (Freitreppe im Innenhof)       */}
      {/* ============================================================= */}
      {/* Upper terrace landing edge */}
      <line x1="220" y1="292" x2="422" y2="292" stroke="#FFF0E4" strokeOpacity="0.9" strokeWidth="2.5" />

      {/* Upper terrace safety glass railing with top handrail */}
      <rect x="224" y="274" width="194" height="18" stroke="#FFB180" strokeOpacity="0.45" strokeWidth="1.5" />
      <line x1="272" y1="274" x2="272" y2="292" stroke="#FFB180" strokeOpacity="0.4" strokeWidth="1" />
      <line x1="322" y1="274" x2="322" y2="292" stroke="#FFB180" strokeOpacity="0.4" strokeWidth="1" />
      <line x1="372" y1="274" x2="372" y2="292" stroke="#FFB180" strokeOpacity="0.4" strokeWidth="1" />

      {/* Stepped horizontal stairs (treads) in perspective */}
      {[
        [222, 420, 300],
        [223, 419, 309],
        [225, 417, 318],
        [227, 415, 327],
        [229, 413, 336],
        [231, 411, 345],
        [233, 409, 354],
        [235, 407, 363],
        [237, 405, 372],
        [239, 403, 381],
        [241, 401, 390],
        [243, 399, 399],
        [245, 398, 405],
      ].map(([x1, x2, y], idx) => (
        <line
          key={`stair-${idx}`}
          x1={x1}
          y1={y}
          x2={x2}
          y2={y}
          stroke="#FFF0E4"
          strokeOpacity={0.65 + (idx % 2) * 0.25}
          strokeWidth="1.5"
          strokeLinecap="round"
        />
      ))}

      {/* Staircase side concrete plinths and handrails */}
      <line x1="260" y1="403" x2="254" y2="294" stroke="#FFB180" strokeOpacity="0.85" strokeWidth="2" />
      <line x1="394" y1="403" x2="400" y2="294" stroke="#FFB180" strokeOpacity="0.85" strokeWidth="2" />

      {/* Left illuminated plinth light strip along staircase */}
      <polygon
        points="220,292 244,405 240,405 216,292"
        stroke="#FFB180"
        strokeWidth="1.5"
      />
      <line x1="220" y1="292" x2="244" y2="405" stroke="#FFF0E4" strokeOpacity="0.95" strokeWidth="2" />

      {/* ============================================================= */}
      {/* 4. LEFT MULTI-STORY MAIN WING (Hauptgebäude mit Lamellen)     */}
      {/* ============================================================= */}
      {/* Building Outermost Contour */}
      <rect
        x="44"
        y="72"
        width="176"
        height="333"
        stroke="#792506"
        strokeWidth="3.5"
        strokeLinejoin="round"
      />
      <line x1="44" y1="72" x2="220" y2="72" stroke="#FFF0E4" strokeWidth="3" />
      <line x1="220" y1="72" x2="220" y2="405" stroke="#FFF0E4" strokeOpacity="0.9" strokeWidth="3" />

      {/* Floor Divider Beams (Deckenstirnen) */}
      <line x1="44" y1="154" x2="220" y2="154" stroke="#8C2E0B" strokeWidth="6" />
      <line x1="44" y1="154" x2="220" y2="154" stroke="#FFB180" strokeWidth="2" />

      <line x1="44" y1="236" x2="220" y2="236" stroke="#8C2E0B" strokeWidth="6" />
      <line x1="44" y1="236" x2="220" y2="236" stroke="#FFB180" strokeWidth="2" />

      <line x1="44" y1="318" x2="220" y2="318" stroke="#8C2E0B" strokeWidth="6" />
      <line x1="44" y1="318" x2="220" y2="318" stroke="#FFB180" strokeWidth="2" />

      {/* Vertical Window Mullions (Pfosten) */}
      {[74, 104, 134, 164, 194].map((x) => (
        <line
          key={`l-mullion-${x}`}
          x1={x}
          y1="72"
          x2={x}
          y2="405"
          stroke="#FFB180"
          strokeOpacity="0.45"
          strokeWidth="1.5"
        />
      ))}

      {/* LEVEL 4 (Top Floor): Glass + Architectural Green Louvers */}
      <rect x="52" y="84" width="14" height="60" fill="url(#thwsGreenPanel)" stroke="#FFF0E4" strokeWidth="1" />
      <rect x="112" y="84" width="14" height="60" fill="url(#thwsGreenPanel)" stroke="#FFF0E4" strokeWidth="1" />
      <rect x="172" y="84" width="14" height="60" fill="url(#thwsGreenPanel)" stroke="#FFF0E4" strokeWidth="1" />
      {/* Interior ceiling light reflections */}
      <line x1="76" y1="92" x2="102" y2="92" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="1.5" />
      <line x1="136" y1="92" x2="162" y2="92" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="1.5" />
      <line x1="196" y1="92" x2="218" y2="92" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="1.5" />

      {/* LEVEL 3: Glass + Green Louvers */}
      <rect x="82" y="166" width="14" height="60" fill="url(#thwsGreenPanel)" stroke="#FFF0E4" strokeWidth="1" />
      <rect x="142" y="166" width="14" height="60" fill="url(#thwsGreenPanel)" stroke="#FFF0E4" strokeWidth="1" />
      <rect x="202" y="166" width="14" height="60" fill="url(#thwsGreenPanel)" stroke="#FFF0E4" strokeWidth="1" />
      <line x1="48" y1="172" x2="72" y2="172" stroke="#FFF0E4" strokeOpacity="0.75" strokeWidth="1.5" />
      <line x1="106" y1="172" x2="132" y2="172" stroke="#FFF0E4" strokeOpacity="0.75" strokeWidth="1.5" />
      <line x1="166" y1="172" x2="192" y2="172" stroke="#FFF0E4" strokeOpacity="0.75" strokeWidth="1.5" />

      {/* LEVEL 2: Glass + Green Louvers */}
      <rect x="52" y="248" width="14" height="60" fill="url(#thwsGreenPanel)" stroke="#FFF0E4" strokeWidth="1" />
      <rect x="112" y="248" width="14" height="60" fill="url(#thwsGreenPanel)" stroke="#FFF0E4" strokeWidth="1" />
      <rect x="172" y="248" width="14" height="60" fill="url(#thwsGreenPanel)" stroke="#FFF0E4" strokeWidth="1" />
      {/* Interior lit staircase */}
      <line x1="76" y1="302" x2="102" y2="258" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="2" />
      <line x1="136" y1="302" x2="162" y2="258" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="2" />

      {/* LEVEL 1 (Ground Floor Entrance): Glass Portal & Double Doors */}
      <rect x="52" y="330" width="14" height="64" fill="url(#thwsGreenPanel)" stroke="#FFF0E4" strokeWidth="1" />
      <rect x="106" y="326" width="50" height="79" stroke="#FFF0E4" strokeWidth="2" />
      <line x1="131" y1="326" x2="131" y2="405" stroke="#FFF0E4" strokeWidth="2" />
      <line x1="127" y1="364" x2="127" y2="376" stroke="#FFB180" strokeWidth="2" />
      <line x1="135" y1="364" x2="135" y2="376" stroke="#FFB180" strokeWidth="2" />
      <line x1="166" y1="394" x2="214" y2="344" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="2" />

      {/* ============================================================= */}
      {/* 5. RIGHT PAVILION WING (Flachbau - Birebir Fotoğraf Uyumlu)  */}
      {/* ============================================================= */}
      {/* Courtyard Horizontal Baseline: Building rests firmly on level ground y=405 */}
      <line x1="422" y1="405" x2="696" y2="405" stroke="#792506" strokeWidth="5" strokeLinecap="round" />
      <line x1="422" y1="405" x2="696" y2="405" stroke="#FFB180" strokeWidth="2" strokeLinecap="round" />

      {/* Cantilevered Roof Slab with Fascia (Thin, elegant concrete plane in perspective) */}
      <polygon
        points="420,188 694,148 694,156 420,196"
        stroke="#792506"
        strokeWidth="3.5"
        strokeLinejoin="round"
      />
      <line x1="420" y1="188" x2="694" y2="148" stroke="#FFF0E4" strokeWidth="2.5" />
      <line x1="420" y1="196" x2="694" y2="156" stroke="#FFB180" strokeOpacity="0.6" strokeWidth="1.5" />

      {/* Intermediate Floor Divider Beam (between Ground Floor and Upper Floor) */}
      <polygon
        points="422,306 690,280 690,290 422,316"
        stroke="#8C2E0B"
        strokeWidth="3"
        strokeLinejoin="round"
      />
      <line x1="422" y1="306" x2="690" y2="280" stroke="#FFB180" strokeWidth="2" />

      {/* Upper Floor Transom Line (Kämpferleiste) - green panels and glass hang from here */}
      <line x1="422" y1="212" x2="690" y2="172" stroke="#FFB180" strokeOpacity="0.55" strokeWidth="1.5" />

      {/* 
        RIGHT WING ARCHITECTURAL BAYS & VERTICAL MULLIONS (Pfosten):
        All posts are strictly 90° VERTICAL (x1 === x2), perfectly upright!
        Regular architectural bay spacing at: x = 422, 460, 498, 536, 574, 612, 650, 688
      */}
      {[422, 460, 498, 536, 574, 612, 650, 688].map((x) => {
        // Perspective y coordinates along the sloped roof and floor lines:
        const t = (x - 422) / (688 - 422);
        const yRoof = Math.round(196 - t * 40);
        const yFloorTop = Math.round(306 - t * 26);
        const yFloorBottom = Math.round(316 - t * 26);

        return (
          <g key={`r-mullion-${x}`}>
            {/* Upper floor vertical mullion */}
            <line x1={x} y1={yRoof} x2={x} y2={yFloorTop} stroke="#FFB180" strokeOpacity="0.85" strokeWidth="1.8" />
            {/* Ground floor vertical mullion (drops down to courtyard ground y=405) */}
            <line x1={x} y1={yFloorBottom} x2={x} y2="405" stroke="#FFB180" strokeOpacity="0.85" strokeWidth="1.8" />
          </g>
        );
      })}

      {/* 
        UPPER FLOOR: AUTHENTIC THWS GREEN ENAMELED PANELS
        Matching the real photo:
        - Flush, crisp rectangular panels integrated directly into the window frame (NO floating pills!).
        - Positioned in alternating bays with fine architectural pinstripes.
        - Warm fluorescent ceiling lights shining through the adjacent glass panes.
      */}

      {/* Bay 2 Green Panel (x = 462 to 478) */}
      <polygon
        points="462,206 478,203 478,300 462,302"
        fill="url(#thwsGreenPanel)"
        stroke="#FFF0E4"
        strokeWidth="1.5"
        strokeLinejoin="round"
      />
      <line x1="470" y1="205" x2="470" y2="301" stroke="#FFF0E4" strokeOpacity="0.4" strokeWidth="1" />

      {/* Bay 4 Green Panel (x = 538 to 554) */}
      <polygon
        points="538,194 554,192 554,289 538,291"
        fill="url(#thwsGreenPanel)"
        stroke="#FFF0E4"
        strokeWidth="1.5"
        strokeLinejoin="round"
      />
      <line x1="546" y1="193" x2="546" y2="290" stroke="#FFF0E4" strokeOpacity="0.4" strokeWidth="1" />

      {/* Bay 6 Green Panel (x = 614 to 630) */}
      <polygon
        points="614,183 630,181 630,278 614,280"
        fill="url(#thwsGreenPanel)"
        stroke="#FFF0E4"
        strokeWidth="1.5"
        strokeLinejoin="round"
      />
      <line x1="622" y1="182" x2="622" y2="279" stroke="#FFF0E4" strokeOpacity="0.4" strokeWidth="1" />

      {/* Upper Floor Interior Ceiling Fluorescent Light Tubes (as seen in photo) */}
      <line x1="426" y1="222" x2="684" y2="182" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="1.5" strokeDasharray="14 8" />
      <line x1="426" y1="236" x2="684" y2="196" stroke="#FFF0E4" strokeOpacity="0.5" strokeWidth="1.5" strokeDasharray="14 8" />

      {/* 
        GROUND FLOOR: FULL HEIGHT PANORAMIC GLASS CURTAIN WALL (As seen in photo!)
        - 100% transparent glass, no green panels on ground floor.
        - Interior open staircase ascending to upper floor.
        - Structural cylindrical concrete columns.
      */}
      {/* Interior prominent concrete staircase rising diagonally */}
      <line x1="568" y1="398" x2="664" y2="324" stroke="#FFF0E4" strokeOpacity="0.95" strokeWidth="2.5" />
      <line x1="568" y1="388" x2="664" y2="314" stroke="#FFF0E4" strokeOpacity="0.5" strokeWidth="1.5" />
      {/* Stair treads */}
      {[
        [580, 390, 592, 390],
        [600, 374, 612, 374],
        [620, 358, 632, 358],
        [640, 342, 652, 342],
      ].map(([x1, y1, x2, y2], idx) => (
        <line key={`r-stair-step-${idx}`} x1={x1} y1={y1} x2={x2} y2={y2} stroke="#FFF0E4" strokeOpacity="0.75" strokeWidth="1.5" />
      ))}

      {/* Interior circular concrete support columns visible through glass */}
      <line x1="518" y1="318" x2="518" y2="405" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="2.5" />
      <line x1="632" y1="304" x2="632" y2="405" stroke="#FFF0E4" strokeOpacity="0.8" strokeWidth="2.5" />
    </svg>
  );
}
