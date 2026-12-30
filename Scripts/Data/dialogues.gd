class_name D
## Kho loi thoai Chuong 1 - Ba Lan (bam sat tai lieu thiet ke).


static func say(who: String, text: String, type: String = "speech") -> Dictionary:
	return {"who": who, "text": text, "type": type}


static func think(text: String) -> Dictionary:
	return {"who": "Hạnh", "text": text, "type": "thought"}


static func narr(text: String, auto: float = 0.0) -> Dictionary:
	return {"text": text, "type": "narration", "auto": auto}


static func phone(who: String, text: String) -> Dictionary:
	return {"who": who, "text": text, "type": "phone"}


static func cue(cue_name: String) -> Dictionary:
	return {"type": "cue", "name": cue_name}


# ---------------------------------------------------------------- Canh 1
static func phone_msg_mom() -> Array:
	return ["Con ngủ chưa?", "Mấy hôm nay cha con yếu lắm.", "Khi nào rảnh thì gọi về cho mẹ."]


static func call_mom() -> Array:
	return [
		phone("Mẹ", "Hạnh à..."),
		say("Hạnh", "Sao giờ này mẹ còn chưa ngủ?"),
		phone("Mẹ", "Cha mày... cha mày yếu lắm rồi."),
		say("Hạnh", "Cha bị làm sao?"),
		phone("Mẹ", "Bác sĩ nói không biết còn được bao lâu nữa."),
		narr("Hạnh im lặng."),
		phone("Mẹ", "Ông ấy muốn gặp mày."),
		phone("Mẹ", "Mày về đi con. Mẹ xin mày."),
		narr("Cuộc gọi kết thúc."),
		think("Ba lần cuối... Tôi không biết tại sao mẹ lại nói như vậy.\nCả đời ông ấy chưa từng gọi tôi về chỉ để gặp tôi."),
	]


# ---------------------------------------------------------------- Canh 2
static func ride_driver_part1() -> Array:
	return [
		say("Tài xế", "Cháu là con Hạnh nhà ông Phát đúng không?"),
		say("Hạnh", "Dạ."),
		say("Tài xế", "Nghe nói ông ấy bệnh nặng lắm."),
		say("Hạnh", "Dạ, cháu về thăm ba."),
		say("Tài xế", "Lần này về được ít hôm con?"),
		say("Hạnh", "Dạ chắc 1-2 ngày, con lên lại Sài Gòn làm ạ."),
		say("Tài xế", "À, thế thì hơi vội nhỉ."),
	]


static func ride_driver_part2() -> Array:
	return [
		say("Tài xế", "Nhà con còn thằng anh lớn, hổm rầy ba con đem trại bò giao cho nó chăm hết."),
		say("Hạnh", "Dạ, ba giao lại cho ảnh hết rồi."),
		say("Tài xế", "Chắc ba con còn cái nhà để cho con gái rượu rồi."),
		say("Hạnh", "Chắc... không đâu ạ."),
	]


static func ride_driver() -> Array:
	return ride_driver_part1() + ride_driver_part2()


static func arrive() -> Array:
	return [
		say("Ông Long", "Đến đầu ngõ nhà cháu rồi đấy."),
		say("Hạnh", "Dạ, cháu cảm ơn bác Long nhiều ạ."),
		say("Ông Long", "Không có gì. Cứ vào nghỉ ngơi đi, sáng sớm mai lên viện thăm ông Phát thì bác chạy qua đón."),
	]


static func enter_home_thought() -> Array:
	return [
		think("Cửa nhà chỉ khép hờ, bên trong tối om chỉ còn hai ngọn đèn thờ đỏ leo lét.\nMình bật công tắc đèn ngay cạnh cửa lên rồi đi theo hành lang bên trái vào phòng cất hành lý trước đã."),
	]


static func put_luggage_done() -> Array:
	return [
		think("Đặt chiếc ba lô lên kệ và để sẵn chiếc nón bảo hiểm trên bàn học, hai vai mới thấy rã rời sau cả chặng đường đêm."),
	]


static func mom_call_home() -> Array:
	return [
		phone("Mẹ", "Hạnh hả con? Xe ông Long chở về tới nhà chưa?"),
		say("Hạnh", "Dạ con vừa vào nhà, mới cất hành lý trong phòng xong. Khuya rồi mẹ ở trên viện với ba chưa nghỉ ạ?"),
		phone("Mẹ", "Mẹ thức canh chai dịch truyền cho ba mày, đêm nay mẹ ở lại trên bệnh viện luôn."),
		phone("Mẹ", "Ở nhà một mình nhớ ra đóng kỹ cổng ngoài sân rồi đóng cửa nhà chính, cài then gỗ lại cẩn thận nghe chưa."),
		say("Hạnh", "Dạ, tí con ra đóng cổng với cài cửa ngay."),
		phone("Mẹ", "Dưới bếp trong lồng bàn mẹ có phần cơm với đĩa cá kho đấy, xuống ăn tạm mấy miếng cho ấm bụng chứ đi xe đêm lạnh. Ăn xong nhớ mang chén bát ra chỗ rửa chén rửa sạch sẽ để khỏi kiến."),
		phone("Mẹ", "Rồi đi ngủ sớm đi con. Mẹ dặn ông Long rồi, sáng mai đúng 5 giờ ông ấy chạy xe qua đón con lên bệnh viện thăm ba."),
		say("Hạnh", "Dạ con nhớ rồi. Mẹ trên đó cũng tranh thủ chợp mắt một chút nhé."),
		phone("Mẹ", "Ừ, đóng cổng đóng cửa rồi ăn cơm đi con. Mẹ cúp máy đây."),
		narr("Cuộc gọi kết thúc."),
	]


static func close_gate_done() -> Array:
	return [
		narr("Hai cánh cổng sắt khép lại, Hạnh quấn dây xích sắt và bấm ổ khóa lại cẩn thận giữa màn đêm yên ắng."),
	]


static func close_main_door_done() -> Array:
	return [
		narr("Hai cánh cửa nhà chính khép chặt, Hạnh vặn ổ khóa hiện đại và gài chốt an toàn chắc chắn ngăn hẳn gió lạnh ngoài hiên."),
	]


static func parents_door_locked() -> Array:
	return [
		narr("Cửa phòng ngủ của ba mẹ đã được khóa ổ đồng từ bên ngoài."),
		think("Trước lúc lên viện trông ba chắc mẹ đã khóa cẩn thận rồi. Tạm thời mình không vào làm xáo trộn đồ đạc trong này."),
	]


static func brother_door_locked() -> Array:
	return [
		narr("Cửa phòng ngủ của anh Quý bị gài chốt sắt và khóa chặt từ bên ngoài."),
		think("Từ hồi anh trai dọn ra trông trại bò, căn phòng cuối hành lang này lúc nào cũng khóa chốt im ỉm như vậy."),
	]


static func eat_mom_dinner() -> Array:
	return [
		think("Mâm cơm mẹ để phần dưới lồng bàn: bát cơm trắng đầy, đĩa cá kho tiêu với tô canh rau vẫn được đậy kỹ."),
		narr("Hạnh ngồi xuống bàn gỗ, lặng lẽ ăn hết phần cơm mẹ chuẩn bị cho ấm bụng rồi gom chén đũa lại."),
		think("Cơm quê mẹ nấu lúc nào cũng vừa miệng... Mình mang chén bát ra chỗ rửa chén ngay góc bếp rửa sạch đã."),
	]


static func kitchen_sink_idle() -> Array:
	return [
		narr("Khu vực rửa chén lát gạch sạch sẽ với bồn inox, vòi nước và kệ úp chén xếp gọn ngay góc bếp."),
	]


static func wash_dishes_done() -> Array:
	return [
		narr("Hạnh vặn vòi nước, tráng sạch chén đũa với nước rửa chén rồi úp ngay ngắn lên kệ ráo nước."),
		think("Xong xuôi sạch sẽ rồi. Kiểm tra lại cửa nẻo ổn thỏa là mình có thể vào phòng ngủ tới 5 giờ sáng."),
	]


static func kitchen_sink_clean() -> Array:
	return [
		think("Chén bát đã rửa sạch và úp gọn trên kệ ráo nước rồi."),
	]


static func home_altar() -> Array:
	return [
		narr("Bàn thờ gia tiên sơn son thếp vàng đặt trang trọng ở chính giữa gian trung tâm. Hai ngọn đèn thờ đỏ leo lét, chân nhang vẫn còn mới."),
	]


static func home_truong_ky() -> Array:
	return [
		think("Bộ trường kỷ gỗ gụ bóng nước thời gian. Trên khay vẫn đặt sẵn ấm trà nguội và bốn chiếc chén sứ."),
	]


static func home_tu_che() -> Array:
	return [
		narr("Tủ chè gỗ khảm cũ kỹ đặt sát vách gỗ. Phía trên là chiếc đồng hồ quả lắc vẫn đều đặn điểm từng nhịp tích tắc trong đêm vắng."),
	]


static func parents_bed() -> Array:
	return [
		narr("Giường gỗ gụ chạm bốn cọc màn trong phòng ngủ của ba mẹ. Chiếu cói và chăn bông được mẹ gấp phẳng phiu trước lúc lên viện."),
	]


static func parents_nightstand() -> Array:
	return [
		think("Trên tủ đầu giường của ba vẫn còn phích nước nóng đỏ và khay thuốc uống dở. Chắc mấy hôm trước ở nhà ba đã đau nhiều lắm."),
	]


static func parents_wardrobe() -> Array:
	return [
		think("Tủ quần áo gỗ lim lớn của ba mẹ, vẫn thoang thoảng mùi gỗ cũ và dầu gió quen thuộc."),
	]


static func parents_chest() -> Array:
	return [
		narr("Chiếc rương gỗ khóa đồng cũ đặt dưới cửa sổ, phía trên là chiếc đài radio nhỏ mà ba vẫn hay mở nghe tin sáng sớm."),
	]


static func hanh_bed_before_luggage() -> Array:
	return [
		think("Mình đặt ba lô hành lý lên chiếc kệ gỗ bên cạnh trước đã rồi mới nghỉ."),
	]


static func hanh_desk() -> Array:
	return [
		think("Bàn học cũ thời cấp ba của mình. Mấy quyển sách giáo khoa trên giá gỗ mẹ vẫn lau sạch bụi như ngày mình còn ở nhà."),
	]


static func hanh_wardrobe() -> Array:
	return [
		think("Tủ quần áo trong phòng mình vẫn còn treo sẵn mấy bộ đồ mặc ở nhà mẹ giặt thơm mùi nắng."),
	]


static func home_dining() -> Array:
	return [
		narr("Bàn ăn tròn bằng gỗ giữa gian bếp rộng. Chiếc lồng bàn mây đậy kỹ mâm cơm mẹ để phần bên dưới."),
	]


static func home_dining_after_eat() -> Array:
	return [
		think("Mình đã ăn xong phần cơm canh mẹ để sẵn. Bát đũa cũng đã xếp gọn lại trên mâm đồng."),
	]


static func home_stove() -> Array:
	return [
		think("Trong lò bếp gạch vẫn còn hơi ấm âm ỉ từ đám than hồng dưới kiềng sắt. Trước khi lên viện chắc mẹ còn kịp hâm lại đồ ăn."),
	]


static func home_cupboard() -> Array:
	return [
		narr("Chạn bát gỗ đóng song con tiện xếp ngay ngắn từng chồng bát đĩa sứ trắng và chum nước mưa mát lạnh bên cạnh."),
	]


static func home_wc_mirror() -> Array:
	return [
		think("Trong tấm gương khung gỗ của nhà vệ sinh, gương mặt tôi phờ phạc sau chuyến xe đêm dài từ Sài Gòn về quê."),
	]


static func wake_up_5am() -> Array:
	return [
		think("5 giờ sáng rồi... Ngoài đường đầu ngõ đã nghe tiếng xe máy của bác Long nổ máy chờ sẵn."),
		think("Mình đội nón bảo hiểm đặt trên bàn từ tối qua, cầm theo điện thoại với ví tiền trên tủ đầu giường rồi ra đi cùng bác Long."),
	]


static func depart_with_ong_long() -> Array:
	return [
		say("Ông Long", "Dậy đúng giờ thế cháu. Lên xe đi, sáng sớm sương lạnh bác chở chạy một mạch là tới bệnh viện huyện thăm ông Phát."),
		say("Hạnh", "Dạ, bác chở cháu lên viện với ba mẹ nhé."),
	]


# ---------------------------------------------------------------- Canh 3
static func nurse() -> Array:
	return [
		say("Hạnh", "Chị ơi, cho em hỏi phòng bệnh ông Phát ở đâu ạ?"),
		say("Y tá", "Ông Phát ở phòng 102. Người nhà phải không?"),
		say("Hạnh", "Dạ, con gái."),
		say("Y tá", "Ông ấy chờ cô từ chiều."),
	]


static func father_intro() -> Array:
	return [
		say("Ông Phát", "Về rồi à?"),
		say("Hạnh", "Dạ."),
		say("Ông Phát", "Ngồi xuống đi."),
		say("Hạnh", "Cha bệnh lâu chưa?"),
		say("Ông Phát", "Cũng được một thời gian."),
		say("Hạnh", "Sao không ai báo cho con?"),
		narr("Ông Phát im lặng."),
		say("Hạnh", "Mẹ nói cha muốn gặp con."),
		say("Ông Phát", "Ừ."),
		say("Hạnh", "Có chuyện gì vậy cha?"),
		narr("Ông Phát quay mặt nhìn ra cửa sổ."),
		cue("look_window"),
		say("Ông Phát", "Mày vẫn ở thành phố à?"),
		say("Hạnh", "Dạ. Công việc cũng bình thường."),
		say("Ông Phát", "Có nhà chưa?"),
		say("Hạnh", "Chưa."),
		say("Ông Phát", "Lương đủ sống không?"),
		say("Hạnh", "Dạ đủ."),
		say("Ông Phát", "Vậy thì tốt."),
		narr("Một khoảng im lặng."),
		say("Ông Phát", "Cha có cái này cho mày."),
		cue("look_back"),
	]


# ---------------------------------------------------------------- Canh 3/4
static func father_leg() -> Array:
	return [
		say("Hạnh", "Chân cha vẫn đau à?"),
		say("Ông Phát", "Chuyện cũ rồi."),
		say("Hạnh", "Mẹ nói cha bị ngã ở chuồng bò."),
		say("Ông Phát", "Ừ. Ngã thôi."),
		narr("Ông Phát nhanh chóng chuyển chủ đề."),
	]


static func father_deed() -> Array:
	return [
		narr("Ông Phát yếu ớt đưa bàn tay gầy guộc, lạnh ngắt nắm lấy tay Hạnh, rồi đặt cuốn sổ đỏ lên lòng bàn tay cô."),
		cue("hold_hand"),
		say("Ông Phát", "Cái nhà đang ở, cha cho con. Về ở với mẹ."),
		say("Hạnh", "Cha... sao tự nhiên cha lại cho con căn nhà?"),
		say("Ông Phát", "Cha già rồi, sức không còn bao nhiêu. Mày ở thành phố thuê trọ khổ sở mãi làm gì..."),
		say("Ông Phát", "Quý có trại bò rồi. Cái nhà gỗ dưới quê cha để lại cho mày. Về ở với mẹ cho đỡ hiu quạnh."),
		narr("Bàn tay ông Phát siết nhẹ thêm một cái rồi buông lỏng. Đây là lần đầu tiên trong đời cha cho cô một thứ có giá trị — và cũng là lần đầu tiên giọng ông dịu lại đến thế."),
	]


static func hospital_mom_greet() -> Array:
	return [
		say("Mẹ", "Hạnh lên rồi hả con? Đêm qua ngủ có được chút nào không?"),
		say("Hạnh", "Dạ con ngủ được một lát rồi bác Long chở lên ngay. Ba trong này sao rồi mẹ?"),
		say("Mẹ", "Ba mày vừa tỉnh, hỏi con từ chiều hôm qua tới giờ. Cứ vào ngồi nói chuyện với ba đi, mẹ ra ngoài lấy phiếu thuốc với châm thêm bình nước sôi một lát."),
		narr("Mẹ vỗ nhẹ lên vai Hạnh rồi lặng lẽ bước ra hành lang, khép hờ cánh cửa phòng 102 lại."),
	]


static func hospital_chart() -> Array:
	return [
		narr("Bảng hồ sơ bệnh án treo cuối giường: 'Trần Văn Phát — Suy kiệt, huyết áp thấp. Vết rạn xương cũ ở cẳng chân phải.'"),
		think("Dưới góc phiếu có dòng ghi chú nhỏ bằng bút chì: 'Vết thương cũ không giống trượt ngã thông thường — bệnh nhân từ chối chụp lại.' Lạ thật..."),
	]


static func father_sign_prompt() -> Array:
	return [
		say("Ông Phát", "Ký vào tờ giấy này đi con."),
		say("Hạnh", "Con phải ký ngay ở đây ạ?"),
		say("Ông Phát", "Ừ. Ký tên mình vào... cho kịp làm thủ tục."),
	]


static func father_after_red_ink() -> Array:
	return [
		think("Khoan đã... Vừa rồi ngòi bút vừa rỉ ra mực đỏ phải không?!"),
		narr("Hạnh chớp mắt nhìn lại trang giấy. Chữ ký của cô vẫn chỉ là nét mực xanh thẫm bình thường, không một vệt đỏ nào."),
		think("Chắc tại đêm qua thiếu ngủ nên mình lại hoa mắt rồi..."),
	]


static func father_after_sign() -> Array:
	return [
		say("Ông Phát", "Tốt rồi... Vậy là cha yên tâm rồi."),
		say("Hạnh", "Cha nghỉ đi. Con sẽ thu xếp công việc rồi về ở với mẹ."),
		narr("Ông Phát khẽ gật đầu, từ từ nhắm mắt lại. Hạnh ôm chặt cuốn sổ đỏ vào ngực, nước mắt cứ thế trào ra."),
		think("Tôi đã khóc. Không phải vì căn nhà.\nMà vì tôi tưởng cuối cùng cha đã thay đổi — cuối cùng ông cũng đã coi tôi là con gái."),
	]


static func epilogue_resign() -> Array:
	return [
		narr("Ba ngày sau, Hạnh quay lại thành phố. Cô đặt lá đơn xin nghỉ việc lên bàn trưởng phòng, thu gọn mấy thùng giấy đồ đạc cũ trong căn phòng trọ chật hẹp và trả lại chìa khóa cho chủ nhà."),
		think("Không còn những đêm mưa nằm nghe tiếng quạt máy kẽo kẹt và tờ hóa đơn tiền nhà dán trên tường nữa.\nMình thực sự có một mái nhà để trở về rồi."),
	]


static func epilogue_move_home() -> Array:
	return [
		narr("Một tuần sau, Hạnh chính thức dọn về quê sống cùng mẹ trong ngôi nhà gỗ ba gian."),
		think("Tôi đã tin rằng chuỗi ngày cũ đã khép lại, rằng cha thực sự đã thay đổi."),
		think("Nhưng lúc đó... tôi không hề biết, cánh cửa phòng ba mẹ và căn phòng khóa chốt cuối hành lang vẫn còn giấu điều gì phía sau nét chữ ký hôm ấy."),
	]


# ---------------------------------------------------------------- Canh 5
static func mom_call_again() -> Array:
	return [
		phone("Mẹ", "Hạnh à."),
		say("Hạnh", "Dạ?"),
		phone("Mẹ", "Cha mày khỏe rồi."),
		say("Hạnh", "Sao ạ?"),
		phone("Mẹ", "Hôm nay ông ấy ngồi dậy được rồi. Còn ăn hết ba chén cơm."),
		say("Hạnh", "Bác sĩ nói sao?"),
		phone("Mẹ", "Không hiểu được. Mấy hôm trước còn yếu lắm."),
		say("Hạnh", "Vậy tốt rồi mẹ."),
		phone("Mẹ", "Ừ. Mày cứ ở nhà với mẹ."),
		narr("Cuộc gọi kết thúc."),
	]
