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
		say("Tài xế", "Đến rồi cháu."),
		say("Hạnh", "Dạ, cháu cảm ơn chú."),
		say("Tài xế", "Không có gì. Chú về đây."),
	]


static func enter_home_thought() -> Array:
	return [
		think("Cửa nhà chỉ khép hờ, đèn gian giữa vẫn để sáng.\nCăn nhà gỗ ba gian rộng lạnh, thoang thoảng mùi gỗ lim cũ lẫn mùi nhang trầm."),
	]


static func home_altar() -> Array:
	return [
		narr("Bàn thờ gia tiên sơn son thếp vàng đặt trang trọng ở chính giữa gian trung tâm. Hai ngọn đèn thờ đỏ leo lét, chân nhang vẫn còn mới."),
	]


static func home_truong_ky() -> Array:
	return [
		think("Bộ trường kỷ gỗ gụ bóng nước thời gian. Trên khay vẫn đặt sẵn ấm trà nguội và bốn chiếc chén sứ."),
	]


static func home_sap_gu() -> Array:
	return [
		narr("Chiếc giường gỗ chạm đặt gọn trong phòng ngủ vách gỗ. Chăn gối vẫn được gấp ngay ngắn như luôn chờ người về nghỉ."),
	]


static func home_tu_che() -> Array:
	return [
		narr("Tủ chè gỗ khảm cũ kỹ ở góc phòng khách. Phía trên là chiếc đồng hồ quả lắc vẫn đều đặn điểm từng nhịp tích tắc trong đêm vắng."),
	]


static func home_wardrobe() -> Array:
	return [
		think("Tủ quần áo bằng gỗ lim vẫn thơm mùi gỗ cũ và long não quen thuộc."),
	]


static func home_dining() -> Array:
	return [
		narr("Bàn ăn tròn bằng gỗ giữa gian bếp rộng. Chiếc lồng bàn mây đậy kỹ mấy chiếc bát sứ sạch."),
	]


static func home_stove() -> Array:
	return [
		think("Trong bếp vẫn còn hơi ấm âm ỉ từ đám than hồng dưới kiềng sắt. Mẹ chắc mới đun nước lúc khuya."),
	]


static func home_cupboard() -> Array:
	return [
		narr("Chạn bát gỗ đóng song con tiện xếp ngay ngắn từng chồng bát đĩa sứ trắng và chum nước mưa mát lạnh bên cạnh."),
	]


static func home_wc_mirror() -> Array:
	return [
		think("Trong tấm gương khung gỗ của nhà vệ sinh, gương mặt tôi phờ phạc sau chuyến xe đêm dài từ Sài Gòn về quê."),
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
		say("Ông Phát", "Căn nhà dưới quê, cha cho mày."),
		say("Hạnh", "Nhà nào ạ?"),
		say("Ông Phát", "Nhà cha đang ở. Mày về ở với mẹ."),
		say("Hạnh", "Sao tự nhiên cha lại cho con?"),
		say("Ông Phát", "Cha già rồi. Sau này còn có chỗ mà ở."),
		say("Ông Phát", "Quý có trại bò rồi. Cái nhà để cho mày."),
		narr("Hạnh nhìn cuốn sổ đỏ. Đây là lần đầu tiên trong đời cha cho cô một thứ có giá trị."),
		think("Tôi đã nghĩ ông ấy chẳng bao giờ nhớ mình có một đứa con gái.\nVậy mà lần đầu tiên, ông lại cho tôi một căn nhà."),
	]


static func father_sign_prompt() -> Array:
	return [
		say("Ông Phát", "Ký đi con."),
		say("Hạnh", "Con phải ký ở đây ạ?"),
		say("Ông Phát", "Ừ. Ký tên mình."),
	]


static func father_after_sign() -> Array:
	return [
		say("Ông Phát", "Tốt rồi."),
		say("Hạnh", "Cha nghỉ đi. Con sẽ về với mẹ."),
		narr("Ông Phát nhắm mắt. Hạnh cầm sổ đỏ."),
		think("Tôi đã khóc. Không phải vì căn nhà.\nMà vì tôi nghĩ cuối cùng cha cũng đã coi tôi là con."),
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
