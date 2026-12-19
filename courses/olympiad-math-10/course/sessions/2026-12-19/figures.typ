// Coordinates are measured from the top left of each drawing.
#let segment(a, b, stroke: 0.65pt + black) = place(
  top + left, line(start: a, end: b, stroke: stroke),
)
#let dot-at(p, filled, radius: 1.05mm) = place(
  top + left, dx: p.at(0) - radius, dy: p.at(1) - radius,
  circle(radius: radius, fill: if filled { black } else { white }, stroke: 0.7pt),
)
#let name-at(p, body) = place(
  top + left, dx: p.at(0) - 4mm, dy: p.at(1) - 1.7mm,
  box(width: 8mm, align(center, text(size: 9pt, body))),
)

#let domino-board(rows, pieces, unit: 7mm) = {
  let width = rows.first().len()
  let height = rows.len()
  box(width: width * unit, height: height * unit)[
    #for (y, row) in rows.enumerate() {
      for (x, shade) in row.enumerate() {
        place(top + left, dx: x * unit, dy: y * unit,
          rect(width: unit, height: unit, fill: luma(shade), stroke: 0.4pt + luma(60%)))
      }
    }
    #for (x, y, w, h) in pieces {
      place(top + left, dx: x * unit, dy: y * unit,
        rect(width: w * unit, height: h * unit, stroke: 1.15pt))
    }
  ]
}

#let boundary() = domino-board(
  ((80%, 80%, 100%, 100%, 100%, 100%),
   (80%, 80%, 100%, 100%, 100%, 100%),
   (100%, 100%, 80%, 80%, 100%, 100%),
   (100%, 100%, 80%, 80%, 100%, 100%)),
  ((0,0,1,2), (1,0,1,2), (2,0,2,1), (4,0,2,1),
   (2,1,2,1), (4,1,2,1), (0,2,2,1), (0,3,2,1),
   (2,2,1,2), (3,2,1,2), (4,2,2,1), (4,3,2,1)),
)

#let five-columns(tiled: true) = domino-board(
  ((100%, 65%, 65%, 65%, 100%), (100%, 65%, 65%, 65%, 100%)),
  if tiled { ((0,0,2,1), (0,1,2,1), (2,0,1,2), (3,0,2,1), (3,1,2,1)) } else { () },
  unit: 8mm,
)

#let counts(repeats) = table(
  columns: (8mm,) * 3, rows: 8mm, align: center + horizon, inset: 0pt,
  stroke: 0.4pt + luma(45%),
  fill: (x,y) => if calc.even(x + y + repeats) { luma(78%) } else { white },
  ..(1,2,1, 2,4,2, 1,2,1).map(n => str(n * repeats)),
)

#let lattice() = {
  let pos(x,y) = (2mm + 5mm*x, 2mm + 5mm*y)
  box(width: 44mm, height: 34mm)[
    #for x in range(9) {
      segment(pos(x,0), pos(x,6), stroke: 0.35pt + luma(70%))
    }
    #for y in range(7) {
      segment(pos(0,y), pos(8,y), stroke: 0.35pt + luma(70%))
    }
    #for x in range(9) {
      for y in range(7) {
        if calc.even(x+y) and x < 8 {
          if y > 0 { segment(pos(x,y), pos(x+1,y - 1)) }
          if y < 6 { segment(pos(x,y), pos(x+1,y+1)) }
        }
        dot-at(pos(x,y), calc.even(x+y), radius: 0.65mm)
      }
    }
  ]
}

#let polygon() = {
  let vertex(i, r: 16mm) = {
    let angle = i*45deg - 67.5deg
    (23mm + r*calc.cos(angle), 22mm + r*calc.sin(angle))
  }
  box(width: 46mm, height: 44mm)[
    #for i in range(8) { segment(vertex(i), vertex(i+1)) }
    #segment(vertex(0), vertex(4), stroke: 1.2pt + black)
    #for i in (1, 2) {
      segment(vertex(i), vertex(4))
      segment(vertex(i+4), vertex(0))
    }
    #for i in range(8) {
      dot-at(vertex(i), i < 4)
      name-at(vertex(i, r: 20mm), if i < 4 { $B_#(i+1)$ } else { $W_#(i - 3)$ })
    }
  ]
}

#let chords(crossed) = {
  let at(i, r: 15mm) = {
    let angle = (i*60 - 120)*1deg
    (21mm + r*calc.cos(angle), 19mm + r*calc.sin(angle))
  }
  box(width: 42mm, height: 38mm)[
    #place(top + left, dx: 6mm, dy: 4mm, circle(radius: 15mm, stroke: 0.55pt))
    #segment(at(0), at(if crossed { 3 } else { 4 }), stroke: 1pt + black)
    #segment(at(1), at(if crossed { 4 } else { 3 }), stroke: 1pt + black)
    #for (i, name) in ((0, $P$), (1, $Q$), (3, $X$), (4, $Y$)) {
      dot-at(at(i), true, radius: 0.65mm)
      name-at(at(i, r: 18.5mm), name)
    }
  ]
}
