// An architectural line drawing of a portico. Geometry is generated locally.
export function Portico() {
  const row = (n: number) => Array.from({ length: n }, (_, i) => i);
  return (
    <svg
      className="portico"
      viewBox="0 0 320 164"
      fill="none"
      stroke="currentColor"
      strokeWidth=".85"
      strokeLinejoin="round"
      strokeLinecap="round"
      aria-hidden="true"
    >
      <defs>
        <pattern id="dots" width="10" height="10" patternUnits="userSpaceOnUse">
          <circle cx="4" cy="4" r=".76" fill="#b5c5eb" stroke="none" />
        </pattern>
        <pattern id="hatch" width="3" height="3" patternUnits="userSpaceOnUse">
          <path d="M0 3 3 0" stroke="#b1c3e9" strokeWidth=".6" />
        </pattern>
        <g id="col" fill="#f8faff">
          <path d="M-7 140h14l-1.8-69h-10.4Z" />
          <path d="M-9 68H9v3H-9zM-7 72H7v3H-7zM-8 136H8v3H-8zM-9 139H9v3H-9z" />
          <path
            d="M-4 77l-1 57M-1.8 77l-.5 57M.8 77v57M3 77l.9 57M5 77l1.2 57"
            strokeWidth=".68"
          />
          <path d="M3 75h2l1 61H4Z" stroke="none" fill="#bbccf3" />
        </g>
        <g id="tree" fill="#f9fbff" stroke="#a2b6e1">
          <path d="M-3 136Q-13 132-8 104Q-4 78 0 66Q7 88 9 112Q12 134 3 136Z" />
          <path d="M0 146V85M0 121l-6-13m6 6 4-8m-4 24 6-10m-6-15-3-7" />
        </g>
      </defs>
      <path
        d="M11 55h291v100H11zM62 23h182v32H62z"
        fill="url(#dots)"
        stroke="none"
        opacity=".8"
      />
      <g stroke="#b5c7ed">
        <path
          d="M23 146H309M5 151H286M36 156H315M54 51H258M77 38V158M233 38V158M150 5V72"
          strokeDasharray="3 4"
        />
        <path d="M34 98q12 0 18-7t20-2m174-20q14-7 22-2t22 3M39 64h25m183 12h44M95 19l6 3 6-4M65 36l5 3 5-3M254 33l6 3 6-4" />
      </g>
      <use href="#tree" transform="translate(52 28) scale(.8)" />
      <use href="#tree" transform="translate(67 -8) scale(1.04)" />
      <use href="#tree" transform="translate(270 7) scale(.96)" />
      <use href="#tree" transform="translate(287 41) scale(.72)" />
      <path fill="#eaf0ff" d="M83 59H230L259 74V141H83Z" />
      <path d="M88 71h169v70H88z" fill="url(#hatch)" />
      {row(5).map((i) => (
        <path
          key={i}
          d={`M${97 + i * 27} 134v-42h12v42zm-2-45h16v3H${95 + i * 27}z`}
          fill="#dae6fc"
        />
      ))}
      <path fill="#f0f5ff" d="M151 14l59 17 54 38-34-15z" />
      {row(10).map((i) => (
        <path
          key={i}
          d={`M${159 + i * 5.9} ${17 + i * 1.72}l53 34`}
          strokeWidth=".55"
        />
      ))}
      <path fill="#e5edff" d="M226 49l39 18v7l-39-10zM226 67l38 10v3l-38-8Z" />
      <use href="#col" transform="translate(251 10) scale(.84 .92)" />
      <use href="#col" transform="translate(235 5) scale(.88 .96)" />
      <path d="M78 52H224V68H78Z" fill="#fbfcff" />
      {row(30).map((i) => (
        <rect
          key={i}
          x={80 + i * 4.8}
          y={56}
          width="1.9"
          height="5"
          fill="#dae6ff"
          strokeWidth=".55"
        />
      ))}
      <path d="M75 53h152v2H75zM76 63h150v4H76z" fill="#f8fbff" />
      {row(6).map((i) => (
        <use key={i} href="#col" x={84 + i * 27} />
      ))}
      <path fill="#f7faff" d="M68 50 151 12l84 38-3 3H71Z" />
      <path d="m70 50 81-35 81 35ZM85 47l66-28 66 28Z" fill="#e8effe" />
      <path d="M95 45 151 22l55 23Z" fill="url(#hatch)" />
      <circle cx="151" cy="35.5" r="9" fill="#f6f9ff" />
      <path
        d="M151 29v12m-5-8h10m-9 0-3 5h6l-3-5m8 0-3 5h6l-3-5m-7 8h6"
        strokeWidth=".72"
      />
      <path
        fill="white"
        d="M75 142h185v4H75zM70 146h194v4H70zM65 150h204v4H65zM59 154h216v4H59Z"
      />
      <path d="M227 142v4m5 0v4m5 0v4m5 0v4M29 158h270M48 161h207" />
    </svg>
  );
}
export function Mark() {
  return (
    <svg
      width="32"
      height="32"
      viewBox="0 0 32 32"
      fill="none"
      aria-hidden="true"
    >
      <rect width="32" height="32" rx="9" fill="#3357DA" />
      <path d="M6 22 12.5 8h4.3l-6.5 14Zm7.6 0L20 8h4.4L18 22Z" fill="white" />
      <path d="m19.2 18.3 2.1-4.5 4.5 8.2h-4.7z" fill="#b9cbff" />
    </svg>
  );
}
