// All coordinates are relative to the top left of the fixed-size drawing.
#let segment(a, b, stroke) = place(top + left, line(start: a, end: b, stroke: stroke))
#let point(p, radius, fill) = place(
  top + left, dx: p.at(0) - radius, dy: p.at(1) - radius,
  circle(radius: radius, fill: fill, stroke: 0.5pt + black),
)
#let caption-at(x, y, body) = place(
  top + left, dx: x - 4mm, dy: y - 1.6mm,
  box(width: 8mm, align(center, text(size: 8pt, body))),
)

#let flight-map() = {
  let city(i, radius: 19mm) = {
    let angle = -90deg + i * 12deg
    (32mm + radius * calc.cos(angle), 25mm + radius * calc.sin(angle))
  }
  box(width: 64mm, height: 51mm)[
    #for i in range(30) {
      segment(city(i), city(calc.rem(i + 1, 30)), 0.7pt + luma(35%))
    }
    #for i in range(3, 30, step: 3) {
      segment(city(0), city(i), 0.55pt + luma(40%))
    }
    #segment(city(1), city(4), (paint: black, thickness: 0.7pt, dash: "dashed"))
    #for i in range(30) {
      let hub = calc.rem(i, 3) == 0
      point(city(i), if hub { 0.9mm } else { 0.55mm }, if hub { black } else { white })
      if hub or i in (1, 4) {
        let p = city(i, radius: 23mm)
        caption-at(p.at(0), p.at(1), str(i))
      }
    }
  ]
}

#let level-walk() = {
  let heights = (0, 1, 2, 1, 0, 1, 0)
  let position(i, h) = (10mm + i * 13mm, 25mm - h * 9mm)
  box(width: 93mm, height: 34mm)[
    #for h in (0, 1, 2) {
      segment(position(0, h), position(6, h), 0.35pt + luma(75%))
      caption-at(4mm, position(0, h).at(1), str(h))
    }
    #segment(position(0, 0.5), position(6, 0.5), (paint: luma(30%), thickness: 0.5pt, dash: "dashed"))
    #caption-at(4mm, position(0, 0.5).at(1), [1/2])
    #for i in range(6) {
      let a = heights.at(i)
      let b = heights.at(i + 1)
      segment(position(i, a), position(i + 1, b), 1pt + black)
      if calc.min(a, b) == 0 {
        point(position(i + 0.5, 0.5), 0.7mm, white)
      }
      caption-at(position(i + 0.5, 0).at(0), 30mm, if b > a { [Д] } else { [М] })
    }
    #for (i, h) in heights.enumerate() { point(position(i, h), 0.58mm, black) }
  ]
}
