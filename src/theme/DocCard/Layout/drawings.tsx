import React from 'react';

const LINE = 'var(--card-diagram-line)';
const BLUE = 'var(--ifm-color-primary)';
const FILL = 'var(--card-diagram-fill)';
const INK = 'var(--card-diagram-ink)';
const RED = '#da1e28';
const GREEN = '#198038';

type Tone = 'plain' | 'blue' | 'ink' | 'soft';

const paint = (tone: Tone) => (tone === 'blue' ? BLUE : tone === 'ink' ? INK : tone === 'soft' ? 'var(--ifm-color-emphasis-300)' : FILL);

let n = 0;
const k = () => `s${n++}`;

const B = (x: number, y: number, w: number, h: number, tone: Tone = 'plain') => (
  <rect key={k()} x={x} y={y} width={w} height={h} fill={paint(tone)} stroke={tone === 'plain' ? LINE : 'none'} />
);
const W = (d: string, dashed = false, color: string = BLUE) => (
  <path key={k()} d={d} fill="none" stroke={color} strokeWidth={1.5} strokeDasharray={dashed ? '4 4' : undefined} />
);
const G = (d: string, dashed = false) => W(d, dashed, LINE);
const R = (d: string) => W(d, true, RED);
const T = (x: number, y: number, w: number, color: string = LINE) => <rect key={k()} x={x} y={y} width={w} height={4} fill={color} />;
const C = (cx: number, cy: number, r: number, tone: Tone = 'plain') => (
  <circle key={k()} cx={cx} cy={cy} r={r} fill={paint(tone)} stroke={tone === 'plain' ? LINE : 'none'} />
);
const X = (cx: number, cy: number) => W(`M${cx - 6} ${cy - 6} L${cx + 6} ${cy + 6} M${cx + 6} ${cy - 6} L${cx - 6} ${cy + 6}`, false, RED);
const K = (cx: number, cy: number) => W(`M${cx - 6} ${cy} l4 5 l8 -10`, false, GREEN);
const L = (x: number, y: number, text: string, white = false) => (
  <text key={k()} x={x} y={y} textAnchor="middle" fontSize={12} fontWeight={600} fill={white ? '#fff' : 'var(--ifm-color-emphasis-800)'}>{text}</text>
);
const person = (cx: number, cy: number, tone: Tone = 'plain') => [
  C(cx, cy - 8, 7, tone),
  <path key={k()} d={`M${cx - 12} ${cy + 14} a12 11 0 0 1 24 0 z`} fill={paint(tone)} stroke={tone === 'plain' ? LINE : 'none'} />,
];
const cylinder = (cx: number, top: number, rx: number, h: number, stroke: string = LINE) => [
  <path key={k()} d={`M${cx - rx} ${top} V${top + h} A${rx} 6 0 0 0 ${cx + rx} ${top + h} V${top}`} fill={FILL} stroke={stroke} />,
  <ellipse key={k()} cx={cx} cy={top} rx={rx} ry={6} fill={FILL} stroke={stroke} />,
];
const doc = (x: number, y: number, lines: string = LINE) => [
  <path key={k()} d={`M${x} ${y} h28 l10 10 v38 h-38 z`} fill={FILL} stroke={LINE} />,
  T(x + 7, y + 18, 22, lines), T(x + 7, y + 27, 16, lines), T(x + 7, y + 36, 22, lines),
];
const clock = (cx: number, cy: number, r = 18) => [
  <circle key={k()} cx={cx} cy={cy} r={r} fill={FILL} stroke={BLUE} strokeWidth={1.5} />,
  W(`M${cx} ${cy} V${cy - r + 6} M${cx} ${cy} L${cx + r - 8} ${cy + 5}`),
];
const lock = (cx: number, cy: number) => [
  <path key={k()} d={`M${cx - 6} ${cy - 3} V${cy - 9} a6 6 0 0 1 12 0 V${cy - 3}`} fill="none" stroke={BLUE} strokeWidth={2} />,
  B(cx - 9, cy - 3, 18, 15, 'blue'),
];
const calendar = (x: number, y: number, blue: number) => [
  B(x, y, 84, 70), B(x, y, 84, 12, 'ink'),
  ...[0, 1, 2, 3].flatMap(row => [0, 1, 2, 3, 4].map(col => B(x + 6 + col * 15, y + 18 + row * 12, 12, 9, row * 5 + col === blue ? 'blue' : 'soft'))),
];
// The three roles of the model, side by side: entry, business flow (blue), connector, then the system.
const chain = (y = 36) => [
  B(20, y, 44, 24), B(84, y, 44, 24, 'blue'), B(148, y, 44, 24), ...cylinder(212, y + 2, 14, 18),
  W(`M64 ${y + 12} H84`), W(`M128 ${y + 12} H148`), W(`M192 ${y + 12} H198`),
];

const SHAPES: Record<string, () => React.ReactNode> = {
  // The model
  'layered-overview': () => [B(20, 10, 150, 20), B(20, 38, 150, 20, 'blue'), B(20, 66, 150, 20), B(194, 10, 26, 76, 'soft'), W('M170 20 H194', true), W('M170 48 H194', true), W('M170 76 H194', true)],
  'scope-and-assumptions': () => [<rect key={k()} x={16} y={12} width={150} height={72} fill="none" stroke={BLUE} strokeDasharray="5 4" />, B(28, 26, 36, 22), B(76, 26, 36, 22, 'blue'), B(124, 26, 30, 22), ...cylinder(60, 60, 14, 12), ...cylinder(118, 60, 14, 12), B(184, 34, 40, 28, 'soft')],
  'vocabulary': () => [0, 1, 2, 3].flatMap(i => [<rect key={k()} x={32} y={16 + i * 18} width={10} height={10} fill={i === 1 ? BLUE : INK} />, T(52, 19 + i * 18, [40, 52, 34, 46][i], INK), T(108, 19 + i * 18, [96, 80, 104, 70][i])]),
  'integration-chain-anatomy': () => [...clock(34, 22, 12), ...doc(16, 50), W('M46 22 H60 V40 H72'), W('M54 72 H60 V56 H72'), B(72, 36, 40, 24), B(126, 36, 40, 24, 'blue'), B(180, 36, 40, 24), W('M112 48 H126'), W('M166 48 H180'), G('M20 90 H220', true)],
  'component-boundaries': () => [G('M86 12 V84', true), G('M154 12 V84', true), B(26, 30, 48, 36), B(98, 30, 44, 36, 'blue'), B(166, 30, 48, 36), T(36, 46, 28), T(176, 46, 28)],
  'lifecycle-of-components-and-contracts': () => [W('M32 48 H208'), ...[32, 76, 120, 164, 208].flatMap((x, i) => [C(x, 48, 12, i === 2 ? 'blue' : 'plain'), L(x, 53, String(i + 1), i === 2)])],
  'blind-spots-of-naive-layering': () => [B(20, 12, 120, 20), B(20, 38, 120, 20), B(20, 64, 120, 20), ...clock(184, 26, 14), ...doc(166, 48), W('M168 26 H140', true, RED), X(154, 74)],
  'limits-and-open-questions': () => [G('M40 40 H200'), <path key={k()} d="M120 40 L108 76 H132 Z" fill={FILL} stroke={LINE} />, B(40, 20, 36, 20), B(164, 14, 36, 26, 'blue'), G('M20 80 H220'), L(120, 64, '?')],
  'conformance-checklist': () => [B(30, 14, 180, 18), B(30, 39, 180, 18), B(30, 64, 180, 18), T(42, 21, 90), T(42, 46, 110), T(42, 71, 70), K(190, 23), K(190, 48), K(190, 73)],

  // Principles
  'a-separation-of-responsibilities': () => [...chain(), ...lock(198, 64)],
  'b-contracts-and-data': () => [B(20, 36, 52, 24), ...doc(101, 24, BLUE), B(168, 36, 52, 24), W('M72 48 H101'), W('M139 48 H168')],
  'c-circulation': () => [B(20, 24, 44, 24), B(98, 24, 44, 24, 'blue'), B(176, 24, 44, 24), W('M64 36 H98'), W('M142 36 H176'), R('M198 48 V72 H120 V48'), X(159, 72)],
  'd-triggering': () => [...clock(44, 48), ...doc(92, 24), B(170, 34, 50, 28, 'blue'), W('M62 48 H80 V72 H160 V52 H170'), W('M130 48 H170')],
  'e-reliability': () => [B(20, 34, 52, 28), B(168, 34, 52, 28, 'blue'), W('M72 48 H168'), <path key={k()} d="M146 34 A28 20 0 1 0 94 34" fill="none" stroke={BLUE} strokeWidth={1.5} strokeDasharray="4 4" />, K(194, 76)],
  'f-governance': () => [...[0, 1, 2].flatMap(col => [0, 1].map(row => B(24 + col * 44, 16 + row * 36, 34, 26, col === 1 && row === 1 ? 'blue' : 'plain'))), <circle key={k()} cx={186} cy={42} r={18} fill="none" stroke={BLUE} strokeWidth={2} />, W('M199 55 L214 72'), K(186, 42)],

  // Patterns
  'request-through-an-entry': () => [...person(28, 48), B(48, 36, 40, 24), B(102, 36, 40, 24, 'blue'), B(156, 36, 40, 24), ...cylinder(214, 38, 10, 18), W('M40 48 H48'), W('M88 48 H102'), W('M142 48 H156'), W('M196 48 H204')],
  'reference-data-by-events': () => [...cylinder(38, 30, 18, 36), W('M56 48 H220', true), ...[100, 146, 192].flatMap((x, i) => [B(x, 14, 28, 22, i === 1 ? 'blue' : 'plain'), W(`M${x + 14} 36 V48`)]), ...[100, 146, 192].map(x => B(x, 62, 28, 18, 'soft'))],
  'file-ingestion-by-reference': () => [...doc(18, 24), B(84, 34, 44, 28, 'blue'), ...cylinder(196, 30, 18, 34), W('M56 48 H84'), W('M128 44 H178'), W('M128 56 H160 V76 H196 V70', true)],
  'command-event-pair': () => [B(20, 14, 60, 28, 'blue'), B(160, 14, 60, 28), W('M80 22 H160'), W('M160 36 H80', true), ...doc(101, 44)],
  'scheduled-run-with-single-execution': () => [...clock(40, 48), B(96, 14, 56, 22, 'blue'), <rect key={k()} x={96} y={42} width={56} height={18} fill="none" stroke={LINE} strokeDasharray="4 4" />, <rect key={k()} x={96} y={66} width={56} height={18} fill="none" stroke={LINE} strokeDasharray="4 4" />, W('M58 48 H76 V25 H96'), K(180, 25)],
  'change-capture-at-the-connector': () => [...cylinder(36, 30, 18, 36), C(36, 52, 4, 'blue'), B(80, 36, 48, 24), W('M54 48 H80'), W('M128 48 H160 V22 H220', true), W('M160 48 H220', true), W('M160 48 V74 H220', true)],
  'wait-with-a-deadline': () => [B(20, 34, 52, 28, 'blue'), G('M72 48 H150', true), ...clock(172, 48), W('M190 48 H220'), R('M150 20 V76')],
  'compensation-across-steps': () => [B(20, 24, 48, 24), B(96, 24, 48, 24), B(172, 24, 48, 24), W('M68 36 H96'), W('M144 36 H172'), X(196, 36), W('M172 66 H144 M96 66 H68', true), W('M120 48 V66 M44 48 V66', true), W('M144 66 l8 -5 M144 66 l8 5 M68 66 l8 -5 M68 66 l8 5')],
  'partner-in-and-out': () => [B(20, 26, 52, 44, 'ink'), B(120, 14, 52, 24), B(120, 58, 52, 24), B(190, 36, 30, 24, 'blue'), W('M72 26 H120'), W('M120 70 H72'), W('M172 26 H205 V36'), W('M205 60 V70 H172')],
  'single-access-to-a-core-system': () => [B(20, 12, 40, 18), B(20, 66, 40, 18), B(20, 39, 40, 18), B(100, 39, 44, 18, 'blue'), ...cylinder(196, 30, 18, 36), W('M60 48 H100'), W('M144 48 H178'), R('M60 21 H150'), R('M60 75 H150'), X(160, 21), X(160, 75)],

  // Case studies
  'monthly-billing-close': () => [...calendar(20, 14, 0), W('M104 48 H130'), ...doc(132, 24), ...doc(176, 24)],
  'edi-orders-from-a-distributor': () => [...doc(30, 18), ...doc(20, 28), B(92, 34, 52, 28, 'blue'), W('M56 48 H92'), W('M144 48 H176'), ...doc(178, 24, BLUE)],
  'erp-prices-with-an-effective-date': () => [...calendar(20, 14, 5), <path key={k()} d="M140 30 H196 L214 48 L196 66 H140 Z" fill={BLUE} />, C(150, 48, 4), W('M104 48 H140', true)],
  'web-order-capture': () => [...person(26, 48), B(48, 36, 52, 24, 'blue'), ...cylinder(140, 30, 16, 26), B(176, 64, 44, 22), W('M38 48 H48'), W('M100 48 H124'), W('M100 54 V75 H176', true)],
  'shared-item-master': () => [...cylinder(40, 30, 20, 36), W('M60 48 H110'), B(110, 34, 30, 28, 'blue'), W('M140 48 H170 V22 H196', true), W('M170 48 H196', true), W('M170 48 V74 H196', true), B(196, 14, 24, 16), B(196, 40, 24, 16), B(196, 66, 24, 16)],
  'onboarding-a-carrier': () => [B(20, 30, 70, 36, 'ink'), B(90, 42, 28, 24, 'ink'), C(40, 70, 7), C(102, 70, 7), W('M130 48 H156'), B(156, 34, 64, 28, 'blue'), T(168, 46, 40, '#fff')],
  'refused-direct-access': () => [B(20, 14, 52, 24), ...cylinder(196, 14, 18, 30), R('M72 26 H178'), X(126, 26), W('M46 38 V72 H196 V50', true), B(108, 62, 36, 20, 'blue')],
  'erp-replacement': () => [...cylinder(178, 14, 16, 22), X(178, 26), ...cylinder(178, 60, 16, 22, BLUE), B(20, 38, 44, 22), B(88, 38, 44, 22, 'blue'), W('M64 49 H88'), G('M132 49 H150 V25 H162', true), W('M150 49 V71 H162')],

  // Reference implementation
  'principle-to-mechanism-mapping': () => [...[0, 1, 2, 3].flatMap(i => [B(24, 12 + i * 19, 56, 14), B(160, 12 + i * 19, 56, 14, i === 1 ? 'blue' : 'plain'), G(`M80 ${19 + i * 19} C120 ${19 + i * 19} 120 ${19 + ((i + 1) % 4) * 19} 160 ${19 + ((i + 1) % 4) * 19}`)])],
  'trigger-typology': () => [...person(32, 48), ...doc(62, 24), ...clock(132, 48, 14), B(160, 38, 20, 20, 'blue'), ...cylinder(206, 34, 12, 20)],
  'api-gateway': () => [...person(32, 30), ...person(32, 70), B(104, 14, 20, 68, 'blue'), B(170, 36, 50, 24), W('M44 32 H104'), W('M44 72 H104'), W('M124 48 H170')],
  'service-mesh': () => [...[[40, 24], [40, 72], [120, 48], [200, 24], [200, 72]].map(([x, y], i) => B(x - 16, y - 10, 32, 20, i === 2 ? 'blue' : 'plain')), G('M56 24 H104 V40 M56 72 H104 V56 M136 48 H168 V24 H184 M168 48 V72 H184'), ...lock(152, 40)],
  'event-bus': () => [G('M20 36 H220'), G('M20 60 H220'), ...[40, 76, 112, 148, 184].map((x, i) => B(x, 42, 22, 12, i === 2 ? 'blue' : 'soft'))],
  'camel-connectors': () => [B(20, 36, 52, 24), B(96, 34, 44, 28, 'blue'), ...cylinder(196, 30, 18, 36), W('M72 48 H96'), W('M140 44 H160 M140 52 H160'), W('M160 40 V56 M166 48 H178')],
  'camel-business-flows': () => [B(20, 36, 40, 24, 'blue'), C(96, 48, 10), B(140, 14, 40, 22), B(140, 60, 40, 22), B(196, 37, 24, 22), W('M60 48 H86'), W('M106 48 H120 V25 H140 M120 48 V71 H140'), W('M180 25 H188 V44 H196 M180 71 H188 V52')],
  'camel-entries': () => [...doc(18, 24), ...person(80, 48), W('M56 48 H66', true), W('M94 48 H124'), B(124, 34, 56, 28, 'blue'), K(204, 48)],
  'common-foundation': () => [...[0, 1, 2].flatMap(row => [0, 1, 2, 3].map(col => B(32 + col * 46 + (row % 2) * 12, 14 + row * 24, 40, 18, row === 2 ? 'ink' : row === 1 && col === 1 ? 'blue' : 'plain')))],
  'kubernetes-gitops-and-policies': () => [W('M24 30 H120'), ...[24, 56, 88, 120].map((x, i) => <circle key={k()} cx={x} cy={30} r={6} fill={i === 3 ? BLUE : FILL} stroke={BLUE} strokeWidth={1.5} />), W('M120 30 H150 V52'), B(140, 52, 80, 32), B(150, 60, 26, 16, 'blue'), B(184, 60, 26, 16), ...lock(40, 70)],
  'governance-roles-and-catalog': () => [...person(34, 30), ...person(34, 72), ...[0, 1].flatMap(col => [0, 1].map(row => B(92 + col * 64, 16 + row * 36, 54, 26, col === 0 && row === 1 ? 'blue' : 'plain'))), W('M48 32 H92', true)],
  'from-api-led-connectivity': () => [...[14, 40, 66].flatMap((y, i) => [B(20, y, 68, 18), W(`M88 ${y + 9} H152`), B(152, y, 68, 18, i === 1 ? 'blue' : 'plain')])],

  // Naming conventions: a name in segments, the components and topics it names, the code of a chain
  'naming-rules': () => [B(16, 30, 44, 24, 'blue'), B(68, 30, 48, 24), B(124, 30, 48, 24), B(180, 30, 44, 24, 'soft'), T(16, 66, 44, INK), T(68, 66, 48), T(124, 66, 48), T(180, 66, 44)],
  'entries-flows-and-connectors': () => [B(14, 34, 44, 28, 'blue'), B(82, 34, 52, 28), B(158, 34, 40, 28), ...cylinder(216, 40, 12, 18), G('M58 48 H82'), G('M134 48 H158'), G('M198 48 H210'), T(14, 74, 44, INK), T(82, 74, 52), T(158, 74, 40)],
  'kafka-topics-and-consumer-groups': () => [B(60, 14, 120, 68, 'soft'), B(72, 30, 96, 14), B(72, 54, 96, 14, 'blue'), B(14, 54, 30, 16), B(200, 22, 28, 16), B(200, 58, 28, 16), G('M44 62 H72'), W('M168 61 H184 V66 H200', true), G('M168 37 H184 V30 H200', true)],
  'codification-of-integration-chains': () => [B(84, 10, 72, 22, 'blue'), G('M120 32 V44 M36 44 H204 M36 44 V56 M120 44 V56 M204 44 V56'), B(16, 56, 40, 24), B(100, 56, 40, 24), B(184, 56, 40, 24), T(24, 86, 24), T(108, 86, 24), T(192, 86, 24)],
  'projects-repositories-and-environments': () => [B(18, 16, 70, 64), T(28, 30, 40, INK), T(36, 44, 40), T(36, 56, 34), T(36, 68, 30), B(124, 14, 100, 18), B(124, 40, 100, 18, 'blue'), B(124, 66, 100, 18), G('M88 48 H124')],
  'adapting-naming-to-an-organization': () => [B(16, 12, 40, 18), B(16, 40, 40, 18, 'soft'), B(16, 68, 40, 18), C(120, 49, 12, 'blue'), G('M56 21 H90 V49 H108'), G('M56 49 H108'), G('M56 77 H90 V49'), B(164, 34, 60, 30), W('M132 49 H164')],

  // Field notes and contributing
  'where-ai-agents-fit': () => [B(16, 34, 40, 28, 'blue'), B(84, 10, 56, 20), B(84, 38, 56, 20, 'soft'), B(84, 66, 56, 20), ...cylinder(204, 40, 18, 22), W('M56 48 H70 V20 H84'), G('M112 30 V38'), G('M112 58 V66'), G('M140 76 H170 V52 H186'), R('M36 62 V92 H204 V72')],
  'principles-applied-to-ai-agents': () => [...[0, 1, 2, 3, 4, 5].map(i => B(20 + i * 30, 14, 22, 22, i === 4 ? 'blue' : 'plain')), ...[0, 1, 2, 3, 4, 5].map(i => B(20 + i * 30, 46, 22, 22, i === 1 ? 'soft' : 'plain')), T(20, 80, 172), K(216, 26), K(216, 58)],
  'agent-tool-access-through-an-entry': () => [B(16, 34, 40, 28, 'blue'), B(78, 30, 36, 36), B(132, 34, 36, 28), B(186, 34, 20, 28), ...cylinder(224, 40, 10, 18), W('M56 48 H78'), G('M114 48 H132'), G('M168 48 H186'), G('M206 48 H214'), R('M36 62 V86 H224 V66'), X(130, 86)],
  'model-inference-inside-a-component': () => [B(16, 30, 44, 36), T(24, 42, 28), T(24, 52, 20), B(84, 30, 40, 36, 'blue'), B(148, 30, 30, 36), K(163, 48), B(202, 16, 26, 22), B(202, 58, 26, 22, 'soft'), W('M60 48 H84'), W('M124 48 H148'), G('M178 40 H190 V27 H202'), G('M178 56 H190 V69 H202')],
  'how-to-write-a-field-note': () => [B(52, 12, 110, 74), G('M64 12 V86'), T(74, 28, 74, INK), T(74, 42, 60), T(74, 54, 70), T(74, 66, 50), <path key={k()} d="M176 78 L210 20 L218 25 L184 83 Z" fill={BLUE} />],
  'proposing-a-change': () => [W('M24 30 H216'), W('M76 30 V64 H164 V30', true), ...[24, 76, 164, 216].map(x => <circle key={k()} cx={x} cy={30} r={6} fill={FILL} stroke={BLUE} strokeWidth={1.5} />), C(100, 64, 6, 'blue'), C(140, 64, 6, 'blue')],
  'writing-and-diagram-style': () => [B(20, 16, 92, 64), T(30, 28, 60, INK), T(30, 40, 70), T(30, 52, 52), T(30, 64, 64), B(132, 22, 32, 20), B(188, 22, 32, 20, 'blue'), B(132, 56, 88, 20), W('M164 32 H188'), W('M148 42 V56')],
};

const SECTION_FALLBACK: Record<string, string> = {
  model: 'layered-overview',
  principles: 'a-separation-of-responsibilities',
  patterns: 'request-through-an-entry',
  naming: 'naming-rules',
  'case-studies': 'web-order-capture',
  'reference-implementation': 'principle-to-mechanism-mapping',
  'ai-and-agents': 'where-ai-agents-fit',
  'field-notes': 'how-to-write-a-field-note',
  contributing: 'proposing-a-change',
};

/** The drawing of a page: its own when it has one, else the drawing of its section. */
export function drawingFor(href: string | undefined): string {
  const parts = (href ?? '').split(/[?#]/)[0].split('/').filter(Boolean);
  const page = parts[parts.length - 1] ?? '';
  if (SHAPES[page]) return page;
  return SECTION_FALLBACK[parts[0] ?? ''] ?? 'layered-overview';
}

export default function CardDrawing({name}: {name: string}): React.ReactElement {
  const shape = SHAPES[name] ?? SHAPES['layered-overview'];
  return (
    <svg viewBox="0 0 240 96" role="presentation" aria-hidden="true" focusable="false">
      {shape()}
    </svg>
  );
}
