import React from "react";
export function Bee({ size = 52 }: { size?: number }) {
  const id = React.useId().replace(/[^a-z0-9]/gi, "");
  return (
    <svg width={size} viewBox="0 0 300 265" aria-hidden="true">
      <defs>
        <clipPath id={id}>
          <path d="M55 143C55 39 214 40 236 124Q245 170 268 181C220 256 55 246 55 143Z" />
        </clipPath>
      </defs>
      <g
        stroke="#21211f"
        strokeWidth="6"
        strokeLinecap="round"
        strokeLinejoin="round"
        fill="#21211f"
      >
        <g fill="#fff">
          <path d="M196 121C194 9 290 22 262 81Q252 106 196 121Z" />
          <path d="M210 123C284 63 310 131 259 135Z" />
        </g>
        <path d="M261 172L282 185L254 194Z" />
        <path
          fill="#ffc83d"
          d="M55 143C55 39 214 40 236 124Q245 170 268 181C220 256 55 246 55 143Z"
        />
        <g clipPath={"url(#" + id + ")"} stroke="none">
          <path fill="#e99916" d="M44 153Q133 270 273 153L282 245H44Z" />
          <path d="M158 54Q245 143 156 246H198Q278 132 196 54Z" />
          <path d="M225 67Q277 163 210 235L297 214V99Z" />
        </g>
        <path fill="none" d="M88 86Q76 42 48 58M138 77Q138 34 166 33" />
        <circle cx="46" cy="58" r="7" />
        <circle cx="167" cy="33" r="7" />
        {[92, 153].map((x) => (
          <g key={x}>
            <ellipse cx={x} cy="145" rx="8" ry="12" />
            <circle cx={x - 3} cy="140" r="3.5" fill="white" stroke="none" />
          </g>
        ))}
        <path d="M112 160Q122 177 133 160" fill="none" strokeWidth="5" />
        <g fill="#ff9072" stroke="none">
          <ellipse cx="79" cy="165" rx="12" ry="7" />
          <ellipse cx="166" cy="165" rx="13" ry="7" />
        </g>
        <path d="M69 118Q83 98 103 96" stroke="#fff6bb" strokeWidth="8" />
        <path d="M72 185Q27 153 28 177Q37 202 77 202M176 193Q130 213 153 225Q171 229 190 211" />
      </g>
    </svg>
  );
}
export function Campus() {
  return (
    <div className="scene" aria-hidden="true">
      <svg
        viewBox="0 0 600 475"
        width="100%"
        fill="none"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <circle cx="309" cy="247" r="213" fill="#ffe9a3" />
        <g stroke="#d9aa46" fill="#fffdf5" strokeWidth="1.6">
          {[
            [43, 161],
            [385, 85],
            [438, 245],
          ].map(([x, y]) => (
            <path
              key={x}
              transform={"translate(" + x + " " + y + ")"}
              d="M0 0Q3 -19 26 -17C34 -60 91 -62 99 -19Q126 -24 133 0Z"
            />
          ))}
        </g>
        <g stroke="#212120" strokeWidth="2.5" strokeDasharray="6 8">
          <path d="M349 226C465 237 546 165 507 133C474 105 435 170 496 171Q557 174 577 92" />
          <path d="M15 273Q115 290 148 233" />
        </g>
        <g fill="#ffc83d" stroke="#262520" strokeWidth="2">
          {[
            [152, 95],
            [409, 260],
            [544, 209],
            [356, 32],
            [62, 218],
          ].map(([x, y]) => (
            <path
              key={x}
              transform={"translate(" + x + " " + y + ")"}
              d="M0 -15Q2 -2 11 0Q2 2 0 15Q-2 2 -11 0Q-2 -2 0 -15"
            />
          ))}
        </g>
        <g fill="#fffaf0" stroke="#42392c" strokeWidth="2.3">
          <path d="M88 434V346H512V434Z" />
          <path fill="#fbc343" d="M73 346L110 310H490L527 346Z" />
          {[105, 132, 159, 186, 396, 423, 450, 477].map((x) => (
            <g key={x}>
              {[357, 395].map((y) => (
                <rect
                  key={y}
                  x={x}
                  y={y}
                  width="14"
                  height="23"
                  fill="#abcbc7"
                />
              ))}
            </g>
          ))}
          <path d="M218 432V335H382V432Z" />
          <path fill="#ffcb4c" d="M199 335L300 275L401 335Z" />
          <path d="M229 326L300 286L371 326Z" />
          <circle cx="300" cy="309" r="12" />
          <path d="M300 301V309L306 313" />
          <path d="M279 429V380A21 21 0 0 1 321 380V429" fill="#597875" />
          <path d="M300 360V428M280 384H320" />
          {[221, 253, 335, 367].map((x) => (
            <g key={x}>
              <rect x={x} y="343" width="12" height="81" />
              <rect x={x - 4} y="339" width="20" height="9" />
              <rect x={x - 4} y="417" width="20" height="9" />
            </g>
          ))}
          <path d="M211 438V425H389V438M201 441V434H399V441" />
          {[62, 534, 130, 465].map((x, i) => (
            <g
              key={x}
              transform={
                "translate(" + x + " 440) scale(" + (i < 2 ? 1 : 0.63) + ")"
              }
            >
              <path
                fill={i % 2 ? "#9eb8a0" : "#bad1ab"}
                d="M0 -20C-67 -19 -38 -143 0 -143C38 -143 65 -19 0 -20Z"
              />
              <path d="M0 0V-107M0 -53L22 -76M0 -72L-16 -90" />
            </g>
          ))}
          <path
            fill="#7ca392"
            d="M21 441Q19 410 51 420Q76 372 110 415Q145 401 154 441ZM438 441Q450 397 481 416Q505 375 538 415Q573 408 579 441Z"
          />
          <path d="M8 441H592M109 453H212M257 453H351M470 453H510" />
        </g>
      </svg>
      <div className="flying">
        <Bee size={300} />
      </div>
    </div>
  );
}
