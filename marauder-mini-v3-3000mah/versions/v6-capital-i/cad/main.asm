partdown 3
// Redrawn from upload 5c6267e668de
// Redrawn from upload a02abe331faf
assembly "Marauder Mini case, v6" {
  use body = part("body.part")
  use cover = part("cover.part")
  use battery = part("battery.part")
  use board = part("board.part")
  use card = part("microsd.part")
  use antenna = part("sma.part", copies: 2, panel: 4.63 mm)
  use lid = part("lid.part")
  use screws = part("screw.part", copies: 4)

  joint body_place = fixed(world, body.base_frame, same_way: true)
  // The battery lies between its stops, 0.45 mm free at each end
  joint battery_place = fixed(body.pack_seat, battery.underside, same_way: true)
  // The cover drops in over the battery, and the lid holds it down
  joint cover_place = fixed(body.cover_seat, cover.seat, same_way: true)
  // The board drops onto the four pegs
  joint board_place = fixed(body.board_seat, board.underside, same_way: true)
  joint card_place = fixed(board.card_slot, card.outer_end, same_way: true)
  joint gps_port = fixed(body.antenna_left, antenna[0].outside_face, same_way: true)
  joint wifi_port = fixed(body.antenna_right, antenna[1].outside_face, same_way: true)
  joint lid_place = fixed(body.lid_seat, lid.seat, same_way: true)
  joint screw_1 = fixed(lid.head_1, screws[0].head, same_way: true)
  joint screw_2 = fixed(lid.head_2, screws[1].head, same_way: true)
  joint screw_3 = fixed(lid.head_3, screws[2].head, same_way: true)
  joint screw_4 = fixed(lid.head_4, screws[3].head, same_way: true)

  check no_collisions(sweep: [])
  // The battery needs air on every side but its underside
  check clearance(battery, lid) >= 0.4 mm
}
