// SINH TỰ ĐỘNG — không sửa tay. data/catalog.csv + data/recipes.csv · npm run data:gen
import type { CatalogItem, Season } from '../types';

export const GAME_CATALOG: CatalogItem[] = [
  {"id":"CROP_01","category":"CROP","subGroup":"Crop_Common","name":"Lúa Nước (Tẻ Thơm)","region":"ALL","unlockLevel":1,"unlockWave":1,"buyCostGold":2,"baseSellGold":4,"maxMarketGold":8,"growOrCraftMinutes":2,"yieldCount":2,"inputIngredients":"1 Hạt Lúa","xpReward":1,"staminaDelta":0,"emoji":"🌾","tags":["STARCH","GRAIN"],"description":"Cây lương thực gốc xay cám và nấu cơm trắng nuôi Lán Thợ, thu kèm Rơm Vàng."},
  {"id":"CROP_02","category":"CROP","subGroup":"Crop_Common","name":"Rau Muống Nước","region":"ALL","unlockLevel":2,"unlockWave":1,"buyCostGold":3,"baseSellGold":6,"maxMarketGold":12,"growOrCraftMinutes":4,"yieldCount":2,"inputIngredients":"1 Hạt Rau Muống","xpReward":2,"staminaDelta":0,"emoji":"🥬","tags":["VEG","HERB"],"description":"Trồng ruộng nước hoặc đất ẩm, làm thức ăn cho Vịt, Ốc và luộc dầm sấu."},
  {"id":"CROP_03","category":"CROP","subGroup":"Crop_Common","name":"Ngô (Bắp) Nếp","region":"ALL","unlockLevel":2,"unlockWave":1,"buyCostGold":4,"baseSellGold":8,"maxMarketGold":16,"growOrCraftMinutes":7,"yieldCount":2,"inputIngredients":"1 Hạt Ngô","xpReward":2,"staminaDelta":0,"emoji":"🌽","tags":["STARCH","SWEET"],"description":"Nguyên liệu xay cám gà, nướng bếp than và nấu sữa bắp nóng."},
  {"id":"CROP_04","category":"CROP","subGroup":"Crop_Common","name":"Hành Lá & Rau Mùi","region":"ALL","unlockLevel":3,"unlockWave":1,"buyCostGold":5,"baseSellGold":10,"maxMarketGold":20,"growOrCraftMinutes":10,"yieldCount":2,"inputIngredients":"1 Hạt Hành Mùi","xpReward":2,"staminaDelta":0,"emoji":"🌿","tags":["SPICE","HERB"],"description":"Gia vị dậy mùi thơm cho Canh cá rô, Phở bò và Bánh cuốn nóng."},
  {"id":"CROP_05","category":"CROP","subGroup":"Crop_Common","name":"Cải Ngọt & Cải Xanh","region":"ALL","unlockLevel":4,"unlockWave":1,"buyCostGold":6,"baseSellGold":12,"maxMarketGold":24,"growOrCraftMinutes":12,"yieldCount":2,"inputIngredients":"1 Hạt Cải","xpReward":3,"staminaDelta":0,"emoji":"🥬","tags":["VEG"],"description":"Nấu canh cải cá rô đồng (món khoái khẩu của Chú Tư Cày) và muối dưa cải."},
  {"id":"CROP_06","category":"CROP","subGroup":"Crop_Common","name":"Khoai Lang Mật","region":"ALL","unlockLevel":5,"unlockWave":1,"buyCostGold":7,"baseSellGold":14,"maxMarketGold":28,"growOrCraftMinutes":15,"yieldCount":2,"inputIngredients":"1 Dây Khoai","xpReward":3,"staminaDelta":0,"emoji":"🍠","tags":["STARCH","SWEET"],"description":"Nguyên liệu ủ cám heo Móng Cái và nướng bếp than hồng."},
  {"id":"CROP_07","category":"CROP","subGroup":"Crop_Common","name":"Đậu Tương (Đậu Nành)","region":"ALL","unlockLevel":5,"unlockWave":1,"buyCostGold":9,"baseSellGold":18,"maxMarketGold":36,"growOrCraftMinutes":20,"yieldCount":2,"inputIngredients":"1 Hạt Đậu Tương","xpReward":4,"staminaDelta":0,"emoji":"🫘","tags":["PROTEIN","GRAIN"],"description":"Làm Đậu phụ làng Mơ rán giòn và nấu Sữa đậu nành nóng."},
  {"id":"CROP_08","category":"CROP","subGroup":"Crop_Common","name":"Dưa Chuột (Dưa Leo)","region":"ALL","unlockLevel":6,"unlockWave":1,"buyCostGold":10,"baseSellGold":20,"maxMarketGold":40,"growOrCraftMinutes":22,"yieldCount":2,"inputIngredients":"1 Hạt Dưa Leo","xpReward":4,"staminaDelta":0,"emoji":"🥒","tags":["VEG","FRUIT"],"description":"Leo giàn tre thấp xanh mát, ăn kèm cơm tấm sườn nướng và làm nộm."},
  {"id":"CROP_09","category":"CROP","subGroup":"Crop_Common","name":"Mía Tím / Mía Lau","region":"ALL","unlockLevel":7,"unlockWave":1,"buyCostGold":12,"baseSellGold":24,"maxMarketGold":48,"growOrCraftMinutes":30,"yieldCount":2,"inputIngredients":"1 Hom Mía","xpReward":5,"staminaDelta":0,"emoji":"🎋","tags":["SWEET","DRINK"],"description":"Ép Nước mía siêu sạch quất tắc và thắng đường mật mía kho cá."},
  {"id":"CROP_10","category":"CROP","subGroup":"Crop_Common","name":"Lạc (Đậu Phộng)","region":"ALL","unlockLevel":7,"unlockWave":1,"buyCostGold":13,"baseSellGold":26,"maxMarketGold":52,"growOrCraftMinutes":35,"yieldCount":2,"inputIngredients":"1 Hạt Lạc","xpReward":5,"staminaDelta":0,"emoji":"🥜","tags":["GRAIN","PROTEIN"],"description":"Làm kẹo lạc uống trà đá chè xanh và ép dầu phộng nguyên chất."},
  {"id":"CROP_11","category":"CROP","subGroup":"Crop_Common","name":"Sả Ớt Hiểm & Gừng Ta","region":"ALL","unlockLevel":8,"unlockWave":1,"buyCostGold":15,"baseSellGold":30,"maxMarketGold":60,"growOrCraftMinutes":45,"yieldCount":2,"inputIngredients":"1 Khóm Sả Ớt","xpReward":6,"staminaDelta":0,"emoji":"🌶️","tags":["SPICE"],"description":"Gia vị cay nồng không thể thiếu cho Ốc hấp sả, Cá kho và Phở bò."},
  {"id":"CROP_12","category":"CROP","subGroup":"Crop_Common","name":"Đậu Xanh Lòng Vàng","region":"ALL","unlockLevel":8,"unlockWave":1,"buyCostGold":16,"baseSellGold":32,"maxMarketGold":64,"growOrCraftMinutes":50,"yieldCount":2,"inputIngredients":"1 Hạt Đậu Xanh","xpReward":7,"staminaDelta":0,"emoji":"🟢","tags":["GRAIN","SWEET"],"description":"Làm nhân Bánh chưng Tết, Bánh Pía sầu riêng và nấu chè đậu xanh."},
  {"id":"CROP_13","category":"CROP","subGroup":"Crop_Common","name":"Cà Chua Đỏ & Cà Tím","region":"ALL","unlockLevel":9,"unlockWave":2,"buyCostGold":19,"baseSellGold":38,"maxMarketGold":76,"growOrCraftMinutes":60,"yieldCount":2,"inputIngredients":"1 Hạt Cà Chua","xpReward":8,"staminaDelta":0,"emoji":"🍅","tags":["VEG"],"description":"Nấu Bún riêu cua đồng đậu phụ và muối cà pháo giòn tan."},
  {"id":"CROP_14","category":"CROP","subGroup":"Crop_Common","name":"Mướp Hương & Khổ Qua","region":"ALL","unlockLevel":10,"unlockWave":2,"buyCostGold":21,"baseSellGold":42,"maxMarketGold":84,"growOrCraftMinutes":75,"yieldCount":2,"inputIngredients":"1 Hạt Mướp","xpReward":9,"staminaDelta":0,"emoji":"🥒","tags":["VEG"],"description":"Leo giàn tre nở hoa vàng rực rỡ, nấu canh cua đồng thơm lừng."},
  {"id":"CROP_15","category":"CROP","subGroup":"Crop_Common","name":"Lúa Nếp Cái Hoa Vàng","region":"ALL","unlockLevel":11,"unlockWave":2,"buyCostGold":22,"baseSellGold":44,"maxMarketGold":88,"growOrCraftMinutes":80,"yieldCount":2,"inputIngredients":"1 Hạt Nếp Quý","xpReward":10,"staminaDelta":0,"emoji":"🌾","tags":["STARCH","ROYAL"],"description":"Gói bánh chưng bánh tét, làm Cốm Làng Vòng và lai tạo Lúa Tím Đột Biến."},
  {"id":"CROP_16","category":"CROP","subGroup":"Crop_Common","name":"Bầu Sao & Bí Đao","region":"ALL","unlockLevel":12,"unlockWave":2,"buyCostGold":24,"baseSellGold":48,"maxMarketGold":96,"growOrCraftMinutes":90,"yieldCount":2,"inputIngredients":"1 Hạt Bầu Bí","xpReward":10,"staminaDelta":0,"emoji":"🍐","tags":["VEG"],"description":"Trái bầu hồ lô đung đưa dưới giàn tre, nấu Canh bầu nấu tôm \"Chồng chan vợ húp\"."},
  {"id":"CROP_17","category":"CROP","subGroup":"Crop_Common","name":"Khoai Môn & Củ Sắn","region":"ALL","unlockLevel":13,"unlockWave":2,"buyCostGold":26,"baseSellGold":52,"maxMarketGold":104,"growOrCraftMinutes":100,"yieldCount":2,"inputIngredients":"1 Củ Giống","xpReward":11,"staminaDelta":0,"emoji":"🥔","tags":["STARCH"],"description":"Nấu chè khoai môn nước cốt dừa và làm nhân nem rán, bò bía."},
  {"id":"CROP_18","category":"CROP","subGroup":"Crop_Common","name":"Vừng (Mè Đen) & Hạt Sen","region":"ALL","unlockLevel":14,"unlockWave":2,"buyCostGold":28,"baseSellGold":56,"maxMarketGold":112,"growOrCraftMinutes":110,"yieldCount":2,"inputIngredients":"1 Hạt Giống","xpReward":12,"staminaDelta":0,"emoji":"🌰","tags":["GRAIN","SWEET"],"description":"Làm Bánh đa vừng nướng quạt than và chè hạt sen dưỡng tâm."},
  {"id":"CROP_19","category":"CROP","subGroup":"Crop_Common","name":"Sen Đồng Tháp / Hồ Tây","region":"ALL","unlockLevel":15,"unlockWave":2,"buyCostGold":30,"baseSellGold":60,"maxMarketGold":120,"growOrCraftMinutes":120,"yieldCount":2,"inputIngredients":"1 Củ Sen Đầm","xpReward":12,"staminaDelta":0,"emoji":"🪷","tags":["FLOWER","HERB","SWEET"],"description":"Trồng dưới đầm nước, thu Hoa sen, Ngó sen và Lá sen gói Cốm Làng Vòng."},
  {"id":"CROP_20","category":"CROP","subGroup":"Crop_Common","name":"Dưa Hấu Mai An Tiêm","region":"ALL","unlockLevel":16,"unlockWave":3,"buyCostGold":33,"baseSellGold":66,"maxMarketGold":132,"growOrCraftMinutes":135,"yieldCount":2,"inputIngredients":"1 Hạt Dưa Hấu","xpReward":14,"staminaDelta":0,"emoji":"🍉","tags":["FRUIT","SWEET"],"description":"Trái tròn xanh sọc đậm ruột đỏ tươi mát, dùng ghép Dưa Hấu Vuông Tài Lộc."},
  {"id":"CROP_21","category":"CROP","subGroup":"Crop_Common","name":"Nấm Rơm & Mộc Nhĩ","region":"ALL","unlockLevel":17,"unlockWave":3,"buyCostGold":36,"baseSellGold":72,"maxMarketGold":144,"growOrCraftMinutes":150,"yieldCount":2,"inputIngredients":"1 Phôi Nấm + Rơm","xpReward":15,"staminaDelta":0,"emoji":"🍄","tags":["VEG","PROTEIN"],"description":"Trồng trên ụ rơm ẩm sau thu hoạch lúa, dùng làm nhân bánh cuốn và lẩu."},
  {"id":"CROP_22","category":"CROP","subGroup":"Crop_Common","name":"Hoa Nhài & Hoa Cúc Vàng","region":"ALL","unlockLevel":18,"unlockWave":3,"buyCostGold":38,"baseSellGold":76,"maxMarketGold":152,"growOrCraftMinutes":160,"yieldCount":2,"inputIngredients":"1 Khóm Hoa","xpReward":16,"staminaDelta":0,"emoji":"🌼","tags":["FLOWER","CRAFT"],"description":"Ướp trà hoa nhài thượng hạng, thu hút Ong mật và nhuộm lụa tơ tằm."},
  {"id":"CROP_23","category":"TREE","subGroup":"Crop_Tree_Common","name":"Đu Đủ Ruột Đỏ (Lâu Năm)","region":"ALL","unlockLevel":8,"unlockWave":1,"buyCostGold":120,"baseSellGold":18,"maxMarketGold":36,"growOrCraftMinutes":120,"yieldCount":13,"inputIngredients":"Mua Cây (Thu 4 mùa = 13 quả)","xpReward":12,"staminaDelta":-2,"emoji":"🍈","tags":["FRUIT","SWEET"],"description":"Thu hoạch 4 vụ (13 quả), làm gỏi đu đủ tai heo và mứt chua ngọt."},
  {"id":"CROP_24","category":"TREE","subGroup":"Crop_Tree_Common","name":"Dừa Xiêm Xanh (Lâu Năm)","region":"ALL","unlockLevel":10,"unlockWave":2,"buyCostGold":160,"baseSellGold":25,"maxMarketGold":50,"growOrCraftMinutes":180,"yieldCount":13,"inputIngredients":"Mua Cây (Thu 4 mùa = 13 quả)","xpReward":16,"staminaDelta":-2,"emoji":"🥥","tags":["FRUIT","DRINK","SOUTH_SPEC"],"description":"Lấy nước dừa kho Cá Trắm Vũ Đại và cùi dừa làm kẹo, lá dừa đan Áo tơi."},
  {"id":"CROP_25","category":"TREE","subGroup":"Crop_Tree_Common","name":"Ổi Lê & Hồng Xiêm (Lâu Năm)","region":"ALL","unlockLevel":12,"unlockWave":2,"buyCostGold":190,"baseSellGold":28,"maxMarketGold":56,"growOrCraftMinutes":195,"yieldCount":13,"inputIngredients":"Mua Cây (Thu 4 mùa = 13 quả)","xpReward":17,"staminaDelta":-2,"emoji":"🍐","tags":["FRUIT","SWEET"],"description":"Trái cây dân dã giòn ngọt chấm muối ớt, dâng lễ Miếu Thần Nông."},
  {"id":"CROP_26","category":"TREE","subGroup":"Crop_Tree_Common","name":"Chuối Tiêu Quê (Lâu Năm)","region":"ALL","unlockLevel":14,"unlockWave":2,"buyCostGold":220,"baseSellGold":32,"maxMarketGold":64,"growOrCraftMinutes":210,"yieldCount":13,"inputIngredients":"Mua Bụi (Thu 4 mùa = 13 nải)","xpReward":18,"staminaDelta":-2,"emoji":"🍌","tags":["FRUIT","SWEET"],"description":"Khi đốn nhận thêm Thân Chuối băm trộn cám Heo/Vịt và Vỏ chuối làm bẫy trộm."},
  {"id":"CROP_27","category":"TREE","subGroup":"Crop_Tree_Common","name":"Xoài Cát Hòa Lộc (Lâu Năm)","region":"ALL","unlockLevel":15,"unlockWave":3,"buyCostGold":260,"baseSellGold":36,"maxMarketGold":72,"growOrCraftMinutes":225,"yieldCount":13,"inputIngredients":"Mua Cây (Thu 4 mùa = 13 quả)","xpReward":20,"staminaDelta":-2,"emoji":"🥭","tags":["FRUIT","SWEET"],"description":"Trái xoài chín vàng thơm ngọt, làm xoài lắc và chè xoài."},
  {"id":"CROP_28","category":"TREE","subGroup":"Crop_Tree_Common","name":"Mít Thái / Mít Mật (Lâu Năm)","region":"ALL","unlockLevel":17,"unlockWave":3,"buyCostGold":300,"baseSellGold":40,"maxMarketGold":80,"growOrCraftMinutes":240,"yieldCount":13,"inputIngredients":"Mua Cây (Thu 4 mùa = 13 quả)","xpReward":22,"staminaDelta":-3,"emoji":"🍈","tags":["FRUIT","SWEET"],"description":"Làm mít sấy khô tại Xưởng Đồ Khô và sữa chua mít giải nhiệt."},
  {"id":"CROP_29","category":"TREE","subGroup":"Crop_Tree_Common","name":"Tre Làng & Trúc Xanh (Lâu Năm)","region":"ALL","unlockLevel":19,"unlockWave":3,"buyCostGold":240,"baseSellGold":34,"maxMarketGold":68,"growOrCraftMinutes":200,"yieldCount":13,"inputIngredients":"Mua Khóm (Thu 4 mùa = 13 thân)","xpReward":19,"staminaDelta":-3,"emoji":"🎍","tags":["CRAFT","VEG"],"description":"Thu Măng tre nấu canh & Thân tre đan Nón lá, Rổ rá bảo hộ cho Nhân công."},
  {"id":"CROP_30","category":"TREE","subGroup":"Crop_Tree_Common","name":"Cau & Trầu Không (Lâu Năm)","region":"ALL","unlockLevel":21,"unlockWave":5,"buyCostGold":340,"baseSellGold":45,"maxMarketGold":90,"growOrCraftMinutes":260,"yieldCount":13,"inputIngredients":"Mua Cây (Thu 4 mùa = 13 buồng)","xpReward":24,"staminaDelta":-3,"emoji":"🌴","tags":["CRAFT","ROYAL"],"description":"Vật phẩm bắt buộc cho Lễ Cưới Làng Quê & Cúng Tổ Tiên."},
  {"id":"CROP_N01","category":"CROP","subGroup":"Crop_Regional","name":"Cải Cúc & Su Hào (Bắc Bậc 1)","region":"NORTH","unlockLevel":6,"unlockWave":1,"buyCostGold":11,"baseSellGold":22,"maxMarketGold":44,"growOrCraftMinutes":25,"yieldCount":2,"inputIngredients":"1 Hạt Giống Bắc","xpReward":5,"staminaDelta":0,"emoji":"🥬","tags":["VEG","NORTH_SPEC"],"description":"Rau vụ Đông Bắc Bộ ngọt mát - Bán sang miền Trung/Nam nhận +10% Xu."},
  {"id":"CROP_C01","category":"CROP","subGroup":"Crop_Regional","name":"Tỏi Lý Sơn & Ớt Xiêm (Trung Bậc 1)","region":"CENTRAL","unlockLevel":6,"unlockWave":1,"buyCostGold":11,"baseSellGold":22,"maxMarketGold":44,"growOrCraftMinutes":25,"yieldCount":2,"inputIngredients":"1 Hạt Giống Trung","xpReward":5,"staminaDelta":0,"emoji":"🧄","tags":["SPICE","CENTRAL_SPEC"],"description":"Vua gia vị đảo Lý Sơn - Nguyên liệu nấu Bún Bò Huế & Cá Kho Vũ Đại."},
  {"id":"CROP_S01","category":"CROP","subGroup":"Crop_Regional","name":"Bông Điên Điển & Bông Súng (Nam Bậc 1)","region":"SOUTH","unlockLevel":6,"unlockWave":1,"buyCostGold":11,"baseSellGold":22,"maxMarketGold":44,"growOrCraftMinutes":25,"yieldCount":2,"inputIngredients":"1 Hạt Giống Nam","xpReward":5,"staminaDelta":0,"emoji":"🌼","tags":["VEG","FLOWER","SOUTH_SPEC"],"description":"Rau vàng mùa nước nổi Nam Bộ - Nấu Lẩu cá linh bông điên điển trứ danh."},
  {"id":"CROP_N02","category":"CROP","subGroup":"Crop_Regional","name":"Chè Tân Cương Thái Nguyên (Bắc Bậc 2)","region":"NORTH","unlockLevel":10,"unlockWave":2,"buyCostGold":36,"baseSellGold":72,"maxMarketGold":144,"growOrCraftMinutes":150,"yieldCount":2,"inputIngredients":"1 Hạt Chè Bắc","xpReward":15,"staminaDelta":0,"emoji":"🍃","tags":["DRINK","HERB","NORTH_SPEC"],"description":"Búp chè xanh non sao trà đạo, pha Trà đá chè xanh thưởng cho Lán Thợ."},
  {"id":"CROP_C02","category":"CROP","subGroup":"Crop_Regional","name":"Thanh Long Ruột Đỏ (Trung Bậc 2)","region":"CENTRAL","unlockLevel":10,"unlockWave":2,"buyCostGold":36,"baseSellGold":72,"maxMarketGold":144,"growOrCraftMinutes":150,"yieldCount":2,"inputIngredients":"1 Hom Thanh Long","xpReward":15,"staminaDelta":0,"emoji":"🐉","tags":["FRUIT","SWEET","CENTRAL_SPEC"],"description":"Đặc sản Bình Thuận đóng thùng xuất khẩu trên Ga Tàu Thống Nhất."},
  {"id":"CROP_S02","category":"CROP","subGroup":"Crop_Regional","name":"Khóm (Dứa) Cầu Đúc (Nam Bậc 2)","region":"SOUTH","unlockLevel":10,"unlockWave":2,"buyCostGold":36,"baseSellGold":72,"maxMarketGold":144,"growOrCraftMinutes":150,"yieldCount":2,"inputIngredients":"1 Chồi Khóm Nam","xpReward":15,"staminaDelta":0,"emoji":"🍍","tags":["FRUIT","SWEET","SOUTH_SPEC"],"description":"Nấu canh chua cá lóc, Lẩu cá linh và sên mứt khóm ngày Tết."},
  {"id":"CROP_N03","category":"TREE","subGroup":"Crop_Regional","name":"Vải Thiều Thanh Hà (Bắc Bậc 3)","region":"NORTH","unlockLevel":16,"unlockWave":3,"buyCostGold":320,"baseSellGold":42,"maxMarketGold":84,"growOrCraftMinutes":240,"yieldCount":13,"inputIngredients":"Mua Cây Lâu Năm (13 chùm)","xpReward":22,"staminaDelta":-3,"emoji":"🍒","tags":["FRUIT","SWEET","NORTH_SPEC"],"description":"Vòm cây đỏ rực trái vải tiến vua, bón Bùn Phù Sa tăng 30% nổ Hoàng Kim ⭐."},
  {"id":"CROP_C03","category":"TREE","subGroup":"Crop_Regional","name":"Giàn Nho Ninh Thuận (Trung Bậc 3)","region":"CENTRAL","unlockLevel":16,"unlockWave":3,"buyCostGold":320,"baseSellGold":42,"maxMarketGold":84,"growOrCraftMinutes":240,"yieldCount":13,"inputIngredients":"Mua Giàn Lâu Năm (13 chùm)","xpReward":22,"staminaDelta":-3,"emoji":"🍇","tags":["FRUIT","DRINK","CENTRAL_SPEC"],"description":"Chùm nho tím mọng dưới nắng gió Phan Rang, ủ mật nho và mứt nho sấy."},
  {"id":"CROP_S03","category":"TREE","subGroup":"Crop_Regional","name":"Măng Cụt Lái Thiêu (Nam Bậc 3)","region":"SOUTH","unlockLevel":16,"unlockWave":3,"buyCostGold":320,"baseSellGold":42,"maxMarketGold":84,"growOrCraftMinutes":240,"yieldCount":13,"inputIngredients":"Mua Cây Lâu Năm (13 quả)","xpReward":22,"staminaDelta":-3,"emoji":"🟣","tags":["FRUIT","SWEET","SOUTH_SPEC"],"description":"Nữ hoàng trái cây Nam Bộ - Kết hợp Gà Đông Tảo làm Gỏi Gà Măng Cụt Hot Trend!"},
  {"id":"CROP_N04","category":"TREE","subGroup":"Crop_Regional","name":"Nhãn Lồng Hưng Yên & Mận Hậu (Bắc Bậc 4)","region":"NORTH","unlockLevel":18,"unlockWave":3,"buyCostGold":380,"baseSellGold":50,"maxMarketGold":100,"growOrCraftMinutes":280,"yieldCount":13,"inputIngredients":"Mua Cây Lâu Năm (13 chùm)","xpReward":25,"staminaDelta":-3,"emoji":"🍑","tags":["FRUIT","SWEET","NORTH_SPEC"],"description":"Cùi nhãn dày mọng nước, sấy long nhãn nấu chè hạt sen và nuôi Ong mật."},
  {"id":"CROP_C04","category":"TREE","subGroup":"Crop_Regional","name":"Hồ Tiêu Chư Sê & Điều Đỏ (Trung Bậc 4)","region":"CENTRAL","unlockLevel":18,"unlockWave":3,"buyCostGold":380,"baseSellGold":50,"maxMarketGold":100,"growOrCraftMinutes":280,"yieldCount":13,"inputIngredients":"Mua Trụ Lâu Năm (13 giỏ)","xpReward":25,"staminaDelta":-3,"emoji":"🌶️","tags":["SPICE","CENTRAL_SPEC"],"description":"Hạt tiêu cay nồng kho cá Vũ Đại & Hạt điều rang muối xuất khẩu."},
  {"id":"CROP_S04","category":"TREE","subGroup":"Crop_Regional","name":"Vú Sữa Lò Rèn & Chôm Chôm (Nam Bậc 4)","region":"SOUTH","unlockLevel":18,"unlockWave":3,"buyCostGold":380,"baseSellGold":50,"maxMarketGold":100,"growOrCraftMinutes":280,"yieldCount":13,"inputIngredients":"Mua Cây Lâu Năm (13 chùm)","xpReward":25,"staminaDelta":-3,"emoji":"🍎","tags":["FRUIT","SWEET","SOUTH_SPEC"],"description":"Trái ngọt dòng sữa mát lành của miệt vườn Tiền Giang - Vĩnh Long."},
  {"id":"CROP_N05","category":"TREE","subGroup":"Crop_Regional","name":"Bưởi Diễn & Đào Nhật Tân (Bắc Bậc 5)","region":"NORTH","unlockLevel":22,"unlockWave":4,"buyCostGold":440,"baseSellGold":60,"maxMarketGold":120,"growOrCraftMinutes":330,"yieldCount":13,"inputIngredients":"Mua Cây Lâu Năm (13 quả)","xpReward":28,"staminaDelta":-3,"emoji":"🍊","tags":["FRUIT","FLOWER","ROYAL","NORTH_SPEC"],"description":"Đại đặc sản Bắc Bộ - Nấu chè bưởi, chưng Tết và ghép Bưởi Hồ Lô SSR."},
  {"id":"CROP_C05","category":"TREE","subGroup":"Crop_Regional","name":"Cà Phê Buôn Ma Thuột (Trung Bậc 5)","region":"CENTRAL","unlockLevel":22,"unlockWave":4,"buyCostGold":440,"baseSellGold":60,"maxMarketGold":120,"growOrCraftMinutes":330,"yieldCount":13,"inputIngredients":"Mua Cây Lâu Năm (13 giỏ)","xpReward":28,"staminaDelta":-3,"emoji":"☕","tags":["DRINK","SPICE","ROYAL","CENTRAL_SPEC"],"description":"Đại đặc sản Tây Nguyên - Pha Cà phê phin và Cà phê muối Cố Đô."},
  {"id":"CROP_S05","category":"TREE","subGroup":"Crop_Regional","name":"Sầu Riêng Ri6 & Dừa Sáp (Nam Bậc 5)","region":"SOUTH","unlockLevel":22,"unlockWave":4,"buyCostGold":440,"baseSellGold":60,"maxMarketGold":120,"growOrCraftMinutes":330,"yieldCount":13,"inputIngredients":"Mua Cây Lâu Năm (13 trái)","xpReward":28,"staminaDelta":-3,"emoji":"🥭","tags":["FRUIT","SWEET","ROYAL","SOUTH_SPEC"],"description":"Đại đặc sản Nam Bộ - Làm Bánh Pía Sóc Trăng & Chè Khúc Bạch 3 Miền."},
  {"id":"CROP_MUT_01","category":"MUTANT_CROP","subGroup":"Crop_Mutant","name":"Lúa Tím Thảo Dược (Đột Biến Cấp 1)","region":"ALL","unlockLevel":17,"unlockWave":4,"buyCostGold":2000,"baseSellGold":190,"maxMarketGold":380,"growOrCraftMinutes":180,"yieldCount":2,"inputIngredients":"Ghép 2 Lúa Nếp + 1 Phấn Hoa + 2000 Xu (35%)","xpReward":30,"staminaDelta":0,"emoji":"🟣","tags":["STARCH","MUTANT","ROYAL"],"description":"Lai tạo tại Vườn Ươm Chiết Cành (Pity 3 lần). Tỏa đom đóm tím ban đêm."},
  {"id":"CROP_MUT_02","category":"MUTANT_CROP","subGroup":"Crop_Mutant","name":"Dưa Hấu Vuông Tài Lộc (Đột Biến Cấp 2)","region":"ALL","unlockLevel":20,"unlockWave":4,"buyCostGold":4000,"baseSellGold":300,"maxMarketGold":600,"growOrCraftMinutes":240,"yieldCount":2,"inputIngredients":"Ghép 2 Dưa Hấu + 1 Bùn Phù Sa + 4000 Xu (25%)","xpReward":40,"staminaDelta":0,"emoji":"🟩","tags":["FRUIT","MUTANT","ROYAL"],"description":"Lai tạo tại Vườn Ươm Chiết Cành (Pity 4 lần). Chưng bàn thờ Tết +50 Mỹ Quan."},
  {"id":"CROP_MUT_03","category":"MUTANT_CROP","subGroup":"Crop_Mutant","name":"Bưởi Hồ Lô & Sen Nghìn Cánh (Đột Biến VIP)","region":"ALL","unlockLevel":24,"unlockWave":4,"buyCostGold":8000,"baseSellGold":480,"maxMarketGold":960,"growOrCraftMinutes":360,"yieldCount":2,"inputIngredients":"Ghép 1 Bưởi/Sen + 1 Mật Ong + 8000 Xu (15%)","xpReward":60,"staminaDelta":0,"emoji":"🏮","tags":["FRUIT","FLOWER","MUTANT","ROYAL"],"description":"Lai tạo đỉnh cao (Pity 6 lần). Phát sáng lung linh & phát Loa Phường toàn Server!"},
  {"id":"ANI_01","category":"ANIMAL","subGroup":"Livestock_Common","name":"Gà Ri (Trứng Gà Ta)","region":"ALL","unlockLevel":2,"unlockWave":1,"buyCostGold":40,"baseSellGold":14,"maxMarketGold":28,"growOrCraftMinutes":15,"yieldCount":1,"inputIngredients":"1 Cám Gà (2 Lúa + 1 Ngô)","xpReward":4,"staminaDelta":0,"emoji":"🐓","tags":["PROTEIN","EGG"],"description":"Mỗi 3 lần thu trứng nhận thêm 1 Phân Hữu Cơ giảm 30% thời gian cây trồng."},
  {"id":"ANI_02","category":"ANIMAL","subGroup":"Livestock_Common","name":"Chim Cút Đẻ Trứng","region":"ALL","unlockLevel":5,"unlockWave":1,"buyCostGold":65,"baseSellGold":16,"maxMarketGold":32,"growOrCraftMinutes":20,"yieldCount":1,"inputIngredients":"1 Cám Cút (1 Lúa + 1 Đậu)","xpReward":5,"staminaDelta":0,"emoji":"🐦","tags":["PROTEIN","EGG"],"description":"Làm trứng cút lộn xào me tại Chợ Đêm và nhân bánh bao."},
  {"id":"ANI_03","category":"ANIMAL","subGroup":"Livestock_Common","name":"Vịt Cỏ Chạy Đồng (Trứng Vịt)","region":"ALL","unlockLevel":6,"unlockWave":1,"buyCostGold":90,"baseSellGold":19,"maxMarketGold":38,"growOrCraftMinutes":30,"yieldCount":1,"inputIngredients":"1 Cám Vịt (1 Lúa + 1 Rau)","xpReward":6,"staminaDelta":0,"emoji":"🦆","tags":["PROTEIN","EGG"],"description":"Bơi dưới ao chúi đầu mò ốc, giúp làm sạch rong rêu bờ ao."},
  {"id":"ANI_04","category":"ANIMAL","subGroup":"Livestock_Common","name":"Thỏ Trắng & Bồ Câu Pháp","region":"ALL","unlockLevel":8,"unlockWave":1,"buyCostGold":140,"baseSellGold":28,"maxMarketGold":56,"growOrCraftMinutes":45,"yieldCount":1,"inputIngredients":"1 Cỏ Non (1 Rau + 1 Khoai + 1 Đậu)","xpReward":8,"staminaDelta":0,"emoji":"🐇","tags":["PROTEIN"],"description":"Nấu cháo bồ câu hạt sen bồi bổ hồi +30 ⚡ Năng lượng."},
  {"id":"ANI_05","category":"ANIMAL","subGroup":"Livestock_Common","name":"Heo Móng Cái (Thịt Heo Sạch)","region":"ALL","unlockLevel":9,"unlockWave":2,"buyCostGold":250,"baseSellGold":42,"maxMarketGold":84,"growOrCraftMinutes":90,"yieldCount":1,"inputIngredients":"1 Cám Heo (2 Khoai + 1 Ngô + 1 Thân Chuối)","xpReward":12,"staminaDelta":0,"emoji":"🐖","tags":["PROTEIN","MEAT"],"description":"Mỗi 3 lần thu nhận thêm 1 Hộp Trùn Quế làm mồi nuôi cá quý dưới ao."},
  {"id":"ANI_06","category":"ANIMAL","subGroup":"Livestock_Common","name":"Tằm Ăn Lá Dâu (Nhả Tơ Vàng)","region":"ALL","unlockLevel":13,"unlockWave":2,"buyCostGold":320,"baseSellGold":48,"maxMarketGold":96,"growOrCraftMinutes":100,"yieldCount":1,"inputIngredients":"2 Lá Dâu / Lá Chuối Non","xpReward":15,"staminaDelta":0,"emoji":"🐛","tags":["SILK","CRAFT"],"description":"Thu Kén Tơ Tằm dệt quần áo bảo hộ cho Nhân công Lán Thợ & Thời trang 12 Slots!"},
  {"id":"ANI_07","category":"ANIMAL","subGroup":"Livestock_Common","name":"Bò Vàng / Bò Sữa (Sữa Tươi)","region":"ALL","unlockLevel":15,"unlockWave":2,"buyCostGold":600,"baseSellGold":62,"maxMarketGold":124,"growOrCraftMinutes":120,"yieldCount":1,"inputIngredients":"1 Cỏ Ủ (2 Đậu + 1 Mía + 1 Rơm)","xpReward":18,"staminaDelta":0,"emoji":"🐄","tags":["PROTEIN","DAIRY"],"description":"Nguyên liệu pha Cà phê muối, làm sữa chua mít và nấu Phở bò Hà Nội."},
  {"id":"ANI_08","category":"ANIMAL","subGroup":"Livestock_Common","name":"Ong Mật Hoa Nhãn / Hoa Cà Phê","region":"ALL","unlockLevel":17,"unlockWave":3,"buyCostGold":450,"baseSellGold":55,"maxMarketGold":110,"growOrCraftMinutes":140,"yieldCount":1,"inputIngredients":"Hút mật từ Cây ăn quả quanh vườn","xpReward":18,"staminaDelta":0,"emoji":"🐝","tags":["SWEET","MUTANT_MAT"],"description":"Thu Mật Ong Rừng & Phấn Hoa (Nguyên liệu bắt buộc để lai tạo Cây Đột Biến!)."},
  {"id":"ANI_N01","category":"ANIMAL","subGroup":"Livestock_Regional","name":"Gà Đông Tảo Hưng Yên (Bắc)","region":"NORTH","unlockLevel":14,"unlockWave":2,"buyCostGold":180,"baseSellGold":40,"maxMarketGold":80,"growOrCraftMinutes":60,"yieldCount":1,"inputIngredients":"1 Thóc Mầm (2 Lúa + 1 Đậu)","xpReward":14,"staminaDelta":0,"emoji":"🐔","tags":["PROTEIN","ROYAL","NORTH_SPEC"],"description":"Đôi chân đỏ to oai vệ - Làm món Gỏi Gà Đông Tảo Măng Cụt liên vùng."},
  {"id":"ANI_C01","category":"ANIMAL","subGroup":"Livestock_Regional","name":"Dê Núi & Cừu Ninh Thuận (Trung)","region":"CENTRAL","unlockLevel":14,"unlockWave":2,"buyCostGold":180,"baseSellGold":40,"maxMarketGold":80,"growOrCraftMinutes":60,"yieldCount":1,"inputIngredients":"1 Cỏ Ngô (2 Rau + 1 Ngô)","xpReward":14,"staminaDelta":0,"emoji":"🐑","tags":["PROTEIN","CRAFT","CENTRAL_SPEC"],"description":"Cho Sữa Dê béo ngậy & Lông Cừu Trắng dệt trang phục tại Khung Cửi."},
  {"id":"ANI_S01","category":"ANIMAL","subGroup":"Livestock_Regional","name":"Vịt Đồng Lòng Đỏ Son (Nam)","region":"SOUTH","unlockLevel":14,"unlockWave":2,"buyCostGold":180,"baseSellGold":40,"maxMarketGold":80,"growOrCraftMinutes":60,"yieldCount":1,"inputIngredients":"1 Mồi Ốc (1 Lúa + 1 Ốc)","xpReward":14,"staminaDelta":0,"emoji":"🦆","tags":["PROTEIN","EGG","SOUTH_SPEC"],"description":"Làm Trứng vịt muối lòng đỏ son cho nhân Bánh Pía Sầu Riêng Sóc Trăng."},
  {"id":"ANI_N02","category":"ANIMAL","subGroup":"Livestock_Regional","name":"Lợn Bản Cắp Nách / Bò Mông (Bắc VIP)","region":"NORTH","unlockLevel":21,"unlockWave":4,"buyCostGold":550,"baseSellGold":78,"maxMarketGold":156,"growOrCraftMinutes":150,"yieldCount":1,"inputIngredients":"2 Ngô Nếp + 1 Khoai Môn","xpReward":24,"staminaDelta":0,"emoji":"🐗","tags":["PROTEIN","ROYAL","NORTH_SPEC"],"description":"Làm Thịt Trâu/Bò Gác Bếp Tây Bắc thượng hạng phục vụ khách Homestay VIP."},
  {"id":"ANI_C02","category":"ANIMAL","subGroup":"Livestock_Regional","name":"Hươu Sao Hương Sơn Lấy Nhung (Trung VIP)","region":"CENTRAL","unlockLevel":21,"unlockWave":4,"buyCostGold":550,"baseSellGold":78,"maxMarketGold":156,"growOrCraftMinutes":150,"yieldCount":1,"inputIngredients":"2 Cỏ Non + 1 Đậu Xanh","xpReward":24,"staminaDelta":0,"emoji":"🦌","tags":["PROTEIN","ROYAL","CENTRAL_SPEC"],"description":"Thu Lộc Nhung & Sữa Hươu bồi bổ đại tiệc Tiến Vua."},
  {"id":"ANI_S02","category":"ANIMAL","subGroup":"Livestock_Regional","name":"Nhà Nuôi Chim Yến Miệt Vườn (Nam VIP)","region":"SOUTH","unlockLevel":21,"unlockWave":4,"buyCostGold":550,"baseSellGold":78,"maxMarketGold":156,"growOrCraftMinutes":150,"yieldCount":1,"inputIngredients":"Tự bay săn mồi + Nước tinh khiết","xpReward":24,"staminaDelta":0,"emoji":"🕊️","tags":["ROYAL","SOUTH_SPEC"],"description":"Thu Tổ Yến Sào chưng đường phèn hạt sen trị giá cực cao."},
  {"id":"PET_01","category":"PET","subGroup":"Pet_Guard","name":"Chó Phú Quốc Xoáy Lưng","region":"ALL","unlockLevel":5,"unlockWave":1,"buyCostGold":0,"baseSellGold":0,"growOrCraftMinutes":480,"inputIngredients":"Cho ăn 1 Cơm Thịt mỗi 8h","xpReward":30,"staminaDelta":0,"emoji":"🐕","tags":["GUARD","PET"],"description":"50% bắt sống kẻ trộm (Trừ 60 Xu ví trộm + 1 Dép Tổ Ong) & Đào vật tư kho."},
  {"id":"PET_02","category":"PET","subGroup":"Pet_Guard","name":"Mèo Tam Thể / Mèo Mướp","region":"ALL","unlockLevel":7,"unlockWave":1,"buyCostGold":1500,"baseSellGold":0,"growOrCraftMinutes":360,"inputIngredients":"Cho ăn 1 Cá Rô / Sữa mỗi 6h","xpReward":25,"staminaDelta":0,"emoji":"🐈","tags":["GUARD","PET"],"description":"Bắt chuột bảo vệ Bồ Thóc + Tăng 30 Điểm Mỹ Quan Phong Thủy."},
  {"id":"DEF_02","category":"PET","subGroup":"Pet_Guard","name":"Đàn Ngỗng Trời Giữ Vườn","region":"ALL","unlockLevel":12,"unlockWave":3,"buyCostGold":2500,"baseSellGold":0,"growOrCraftMinutes":360,"inputIngredients":"Cho ăn 1 Lúa + 1 Rau mỗi 6h","xpReward":25,"staminaDelta":0,"emoji":"🦢","tags":["GUARD","PET"],"description":"40% mổ kẻ trộm (Trừ 30 Xu ví trộm) - Cộng dồn 70% khi thức cùng Chó Phú Quốc!"},
  {"id":"PET_03","category":"PET","subGroup":"Pet_Guard","name":"Trâu Đen Làng Quê (Cày Ruộng)","region":"ALL","unlockLevel":16,"unlockWave":3,"buyCostGold":0,"baseSellGold":0,"growOrCraftMinutes":480,"inputIngredients":"Đổi bằng Voucher Tàu Hỏa","xpReward":50,"staminaDelta":0,"emoji":"🐃","tags":["BUFF","PET"],"description":"Buff Nội tại: Giảm 10% thời gian chín toàn bộ cây ruộng trong trang trại."},
  {"id":"PET_04","category":"PET","subGroup":"Pet_Guard","name":"Chim Sáo Đen Biết Nói (Lồng Tre)","region":"ALL","unlockLevel":20,"unlockWave":4,"buyCostGold":0,"baseSellGold":0,"growOrCraftMinutes":360,"inputIngredients":"Mở từ Đập Niêu Gacha SSR","xpReward":40,"staminaDelta":0,"emoji":"🐦‍⬛","tags":["BUFF","PET"],"description":"Hót chào khách sang thăm + Báo trước 30 phút mặt hàng Thương Lái Giá Cao!"},
  {"id":"AQUA_01","category":"AQUA","subGroup":"Aquaculture_Common","name":"Cá Rô Đồng","region":"ALL","unlockLevel":3,"unlockWave":1,"buyCostGold":30,"baseSellGold":17,"maxMarketGold":34,"growOrCraftMinutes":20,"yieldCount":1,"inputIngredients":"1 Mồi Cám (1 Lúa + 1 Rau)","xpReward":5,"staminaDelta":0,"emoji":"🐟","tags":["FISH","PROTEIN"],"description":"Mỗi lần kéo lưới tăng +1 Độ Bùn Ao (Đủ 10/10 vét được 3 Xô Bùn Phù Sa)."},
  {"id":"AQUA_02","category":"AQUA","subGroup":"Aquaculture_Common","name":"Tép Đồng & Cá Bống Nhỏ","region":"ALL","unlockLevel":5,"unlockWave":1,"buyCostGold":40,"baseSellGold":21,"maxMarketGold":42,"growOrCraftMinutes":25,"yieldCount":1,"inputIngredients":"1 Cám Gạo Ủ","xpReward":6,"staminaDelta":0,"emoji":"🦐","tags":["FISH","PROTEIN"],"description":"Làm Tép đồng rang khế chua ngọt và Bánh xèo tôm nhảy."},
  {"id":"AQUA_03","category":"AQUA","subGroup":"Aquaculture_Common","name":"Cua Đồng & Ốc Bươu Đen","region":"ALL","unlockLevel":8,"unlockWave":1,"buyCostGold":60,"baseSellGold":26,"maxMarketGold":52,"growOrCraftMinutes":35,"yieldCount":1,"inputIngredients":"2 Rau Muống Ủ","xpReward":8,"staminaDelta":0,"emoji":"🦀","tags":["FISH","PROTEIN"],"description":"Nguyên liệu nấu Bún riêu cua đồng (Anh Sáu Kình mê tít) & Ốc hấp sả."},
  {"id":"AQUA_04","category":"AQUA","subGroup":"Aquaculture_Common","name":"Cá Chép Vàng & Cá Diếc","region":"ALL","unlockLevel":11,"unlockWave":2,"buyCostGold":100,"baseSellGold":34,"maxMarketGold":68,"growOrCraftMinutes":45,"yieldCount":1,"inputIngredients":"1 Ngô + 1 Trùn Quế","xpReward":10,"staminaDelta":0,"emoji":"🐠","tags":["FISH","PROTEIN"],"description":"Nấu cháo cá chép rau thì là và thả cá chép lễ Ông Công Ông Táo."},
  {"id":"AQUA_05","category":"AQUA","subGroup":"Aquaculture_Common","name":"Ếch Đồng & Lươn Vàng","region":"ALL","unlockLevel":13,"unlockWave":2,"buyCostGold":140,"baseSellGold":42,"maxMarketGold":84,"growOrCraftMinutes":60,"yieldCount":1,"inputIngredients":"1 Trùn Quế + 1 Cua Nhỏ","xpReward":12,"staminaDelta":0,"emoji":"🐍","tags":["FISH","PROTEIN"],"description":"Đặt ống trúm tre ven ao - Làm Miến lươn Nghệ An & Ếch xào sả ớt."},
  {"id":"AQUA_06","category":"AQUA","subGroup":"Aquaculture_Common","name":"Cá Trê Vàng & Cá Rô Phi","region":"ALL","unlockLevel":15,"unlockWave":2,"buyCostGold":180,"baseSellGold":50,"maxMarketGold":100,"growOrCraftMinutes":75,"yieldCount":1,"inputIngredients":"1 Cám + 1 Trùn Quế","xpReward":14,"staminaDelta":0,"emoji":"🐡","tags":["FISH","PROTEIN"],"description":"Cá trê nướng trui dầm nước mắm gừng thơm lừng."},
  {"id":"AQUA_07","category":"AQUA","subGroup":"Aquaculture_Common","name":"Cá Lóc (Cá Quả) Đồng","region":"ALL","unlockLevel":17,"unlockWave":3,"buyCostGold":220,"baseSellGold":58,"maxMarketGold":116,"growOrCraftMinutes":90,"yieldCount":1,"inputIngredients":"1 Cua/Ốc + 1 Ngô","xpReward":16,"staminaDelta":0,"emoji":"🐟","tags":["FISH","PROTEIN"],"description":"Làm Cá lóc nướng trui cuốn lá sen non & Canh chua cá lóc."},
  {"id":"AQUA_08","category":"AQUA","subGroup":"Aquaculture_Common","name":"Trai Sông Ngậm Ngọc Trai","region":"ALL","unlockLevel":19,"unlockWave":3,"buyCostGold":280,"baseSellGold":68,"maxMarketGold":136,"growOrCraftMinutes":120,"yieldCount":1,"inputIngredients":"2 Bùn Phù Sa + 1 Đậu","xpReward":20,"staminaDelta":0,"emoji":"🦪","tags":["FISH","PEARL"],"description":"Thu Thịt Trai nấu cháo + 25% cơ hội nổ Ngọc Trai chế tác trang sức 12 Slots!"},
  {"id":"AQUA_09","category":"AQUA","subGroup":"Aquaculture_Common","name":"Ba Ba / Cua Đinh Nuôi Ao Đá","region":"ALL","unlockLevel":23,"unlockWave":4,"buyCostGold":380,"baseSellGold":95,"maxMarketGold":190,"growOrCraftMinutes":180,"yieldCount":1,"inputIngredients":"1 Cá Nhỏ + 1 Ốc Bươu","xpReward":26,"staminaDelta":0,"emoji":"🐢","tags":["FISH","ROYAL"],"description":"Món Ba ba om chuối đậu đại tiệc đãi khách Homestay Thành Phố."},
  {"id":"AQUA_10","category":"AQUA","subGroup":"Aquaculture_Common","name":"Cá Chép Koi Ngũ Sắc (Hồ Cảnh)","region":"ALL","unlockLevel":25,"unlockWave":5,"buyCostGold":450,"baseSellGold":110,"maxMarketGold":220,"growOrCraftMinutes":210,"yieldCount":1,"inputIngredients":"1 Mồi Cao Đạm + 1 Hạt Sen","xpReward":28,"staminaDelta":0,"emoji":"🎏","tags":["FISH","ROYAL"],"description":"Tăng +80 Điểm Mỹ Quan Phong Thủy cho Ao nhà chính."},
  {"id":"AQUA_N01","category":"AQUA","subGroup":"Aquaculture_Regional","name":"Cá Trắm Đen Vũ Đại (Bắc Bậc 1)","region":"NORTH","unlockLevel":15,"unlockWave":3,"buyCostGold":260,"baseSellGold":70,"maxMarketGold":140,"growOrCraftMinutes":150,"yieldCount":1,"inputIngredients":"1 Ốc Bươu + 1 Đậu Tương","xpReward":18,"staminaDelta":0,"emoji":"🐟","tags":["FISH","ROYAL","NORTH_SPEC"],"description":"Đặc sản Ao Bắc Bộ - Nguyên liệu số 1 kho niêu đất Cá Kho Vũ Đại."},
  {"id":"AQUA_C01","category":"AQUA","subGroup":"Aquaculture_Regional","name":"Cá Bống Sông Trà & Tôm Sú (Trung Bậc 1)","region":"CENTRAL","unlockLevel":15,"unlockWave":3,"buyCostGold":260,"baseSellGold":70,"maxMarketGold":140,"growOrCraftMinutes":150,"yieldCount":1,"inputIngredients":"1 Trùn Quế + 1 Ngô","xpReward":18,"staminaDelta":0,"emoji":"🦐","tags":["FISH","CENTRAL_SPEC"],"description":"Đặc sản Ao Trung Bộ - Cá bống sông Trà kho tiêu đất võ."},
  {"id":"AQUA_S01","category":"AQUA","subGroup":"Aquaculture_Regional","name":"Cá Tra, Cá Basa & Cá Linh Non (Nam Bậc 1)","region":"SOUTH","unlockLevel":15,"unlockWave":3,"buyCostGold":260,"baseSellGold":70,"maxMarketGold":140,"growOrCraftMinutes":150,"yieldCount":1,"inputIngredients":"1 Cám Gạo + 1 Bông Điên Điển","xpReward":18,"staminaDelta":0,"emoji":"🐠","tags":["FISH","SOUTH_SPEC"],"description":"Đặc sản Ao Nam Bộ - Nấu Lẩu mắm & Lẩu cá linh bông điên điển."},
  {"id":"AQUA_N02","category":"AQUA","subGroup":"Aquaculture_Regional","name":"Cá Anh Vũ & Cá Lăng Sông Đà (Bắc Bậc 2)","region":"NORTH","unlockLevel":21,"unlockWave":4,"buyCostGold":380,"baseSellGold":92,"maxMarketGold":184,"growOrCraftMinutes":195,"yieldCount":1,"inputIngredients":"1 Trùn Quế + 1 Tép Đồng","xpReward":24,"staminaDelta":0,"emoji":"🐟","tags":["FISH","ROYAL","NORTH_SPEC"],"description":"Làm món Chả cá Lã Vọng Hà Nội trứ danh."},
  {"id":"AQUA_C02","category":"AQUA","subGroup":"Aquaculture_Regional","name":"Cá Chình Suối & Ghẹ Xanh Ô Loan (Trung Bậc 2)","region":"CENTRAL","unlockLevel":21,"unlockWave":4,"buyCostGold":380,"baseSellGold":92,"maxMarketGold":184,"growOrCraftMinutes":195,"yieldCount":1,"inputIngredients":"1 Cá Nhỏ + 1 Cua/Ốc","xpReward":24,"staminaDelta":0,"emoji":"🦀","tags":["FISH","ROYAL","CENTRAL_SPEC"],"description":"Ghẹ xanh hấp bia và cháo ghẹ đầm Ô Loan Phú Yên."},
  {"id":"AQUA_S02","category":"AQUA","subGroup":"Aquaculture_Regional","name":"Cá Tai Tượng & Cá Kèo (Nam Bậc 2)","region":"SOUTH","unlockLevel":21,"unlockWave":4,"buyCostGold":380,"baseSellGold":92,"maxMarketGold":184,"growOrCraftMinutes":195,"yieldCount":1,"inputIngredients":"1 Rau Muống + 1 Cám Đậu","xpReward":24,"staminaDelta":0,"emoji":"🐡","tags":["FISH","ROYAL","SOUTH_SPEC"],"description":"Cá tai tượng chiên xù cuốn bánh tráng & Lẩu cá kèo lá giang."},
  {"id":"AQUA_N03","category":"AQUA","subGroup":"Aquaculture_Regional","name":"Rươi Tứ Kỳ Hải Dương (Bắc VIP)","region":"NORTH","unlockLevel":26,"unlockWave":5,"buyCostGold":500,"baseSellGold":120,"maxMarketGold":240,"growOrCraftMinutes":240,"yieldCount":1,"inputIngredients":"2 Bùn Phù Sa + 1 Đậu","xpReward":30,"staminaDelta":0,"emoji":"🪱","tags":["FISH","ROYAL","NORTH_SPEC"],"description":"Đặc sản Thủy sản VIP Bắc Bộ - Làm Chả rươi vỏ quýt tiến vua."},
  {"id":"AQUA_C03","category":"AQUA","subGroup":"Aquaculture_Regional","name":"Tôm Hùm Bông Phú Yên (Trung VIP)","region":"CENTRAL","unlockLevel":26,"unlockWave":5,"buyCostGold":500,"baseSellGold":120,"maxMarketGold":240,"growOrCraftMinutes":240,"yieldCount":1,"inputIngredients":"1 Cua/Ốc + 1 Cá Nhỏ","xpReward":30,"staminaDelta":0,"emoji":"🦞","tags":["FISH","ROYAL","CENTRAL_SPEC"],"description":"Đặc sản Thủy sản VIP Trung Bộ - Tôm hùm hấp nước dừa sáp."},
  {"id":"AQUA_S03","category":"AQUA","subGroup":"Aquaculture_Regional","name":"Tôm Càng Xanh & Cua Cà Mau (Nam VIP)","region":"SOUTH","unlockLevel":26,"unlockWave":5,"buyCostGold":500,"baseSellGold":120,"maxMarketGold":240,"growOrCraftMinutes":240,"yieldCount":1,"inputIngredients":"1 Trùn Quế + 2 Đậu Tương","xpReward":30,"staminaDelta":0,"emoji":"🦀","tags":["FISH","ROYAL","SOUTH_SPEC"],"description":"Đặc sản Thủy sản VIP Nam Bộ - Cua gạch son rang me xuất khẩu."},
  {"id":"MAC_01","category":"MACHINE","subGroup":"Machine_Core","name":"Cối Xay Cám & Thùng Ủ Mồi Cá","region":"ALL","unlockLevel":2,"unlockWave":1,"buyCostGold":150,"baseSellGold":0,"growOrCraftMinutes":5,"inputIngredients":"Lúa, Ngô, Khoai, Rau, Thân chuối","xpReward":15,"staminaDelta":0,"emoji":"⚙️","tags":["MACHINE","FEED"],"description":"Xay cám Gà, Vịt, Heo, Bò và ủ mồi nuôi Ao Cá (Cô Năm Thảo tự vận hành)."},
  {"id":"MAC_02","category":"MACHINE","subGroup":"Machine_Core","name":"Bếp Củi Quê Mẹ (Nồi Đất Phối Món)","region":"ALL","unlockLevel":4,"unlockWave":1,"buyCostGold":350,"baseSellGold":0,"growOrCraftMinutes":10,"inputIngredients":"Phối 3-4 nguyên liệu VAC bất kỳ","xpReward":25,"staminaDelta":0,"emoji":"🍲","tags":["MACHINE","COOKING"],"description":"Nấu Cơm trắng, Canh cá rô, Cá kho Vũ Đại và sáng tạo 60 công thức ẩn."},
  {"id":"MAC_03","category":"MACHINE","subGroup":"Machine_Core","name":"Lò Làm Đậu Phụ & Bánh Quê","region":"ALL","unlockLevel":8,"unlockWave":1,"buyCostGold":850,"baseSellGold":0,"growOrCraftMinutes":20,"inputIngredients":"Đậu tương, Lúa nếp, Đậu xanh, Vừng","xpReward":40,"staminaDelta":0,"emoji":"🍘","tags":["MACHINE","BAKERY"],"description":"Sản xuất Đậu phụ làng Mơ, Bánh đa vừng, Bánh cuốn nóng, Bánh chưng, Bánh Pía."},
  {"id":"MAC_04","category":"MACHINE","subGroup":"Machine_Core","name":"Quán Nước Đầu Làng (Giải Khát)","region":"ALL","unlockLevel":12,"unlockWave":2,"buyCostGold":1600,"baseSellGold":0,"growOrCraftMinutes":15,"inputIngredients":"Mía, Chè xanh, Cà phê, Sữa bò, Trái cây","xpReward":55,"staminaDelta":0,"emoji":"🧋","tags":["MACHINE","DRINK"],"description":"Ép Nước mía quất tắc, nấu Sữa đậu nành, Trà đá kẹo lạc, Cà phê muối & Chè."},
  {"id":"MAC_05","category":"MACHINE","subGroup":"Machine_Core","name":"Quầy Bún Phở Gia Truyền Ba Miền","region":"ALL","unlockLevel":16,"unlockWave":3,"buyCostGold":3200,"baseSellGold":0,"growOrCraftMinutes":40,"inputIngredients":"Gạo tẻ, Cua đồng, Lươn, Thịt bò, Giò heo","xpReward":85,"staminaDelta":0,"emoji":"🍜","tags":["MACHINE","NOODLE"],"description":"Chế biến Bún riêu cua đồng, Miến lươn Nghệ An, Phở bò Hà Nội, Bún bò Huế."},
  {"id":"MAC_06","category":"MACHINE","subGroup":"Machine_Core","name":"Xưởng Muối Dưa, Mắm & Đồ Khô","region":"ALL","unlockLevel":18,"unlockWave":3,"buyCostGold":4500,"baseSellGold":0,"growOrCraftMinutes":45,"inputIngredients":"Cải xanh, Cà pháo, Mít, Nhãn, Cá cơm","xpReward":100,"staminaDelta":0,"emoji":"🏺","tags":["MACHINE","PICKLE"],"description":"Muối dưa cải cà pháo, sấy mít khô, long nhãn và ủ nước mắm truyền thống."},
  {"id":"MAC_07","category":"MACHINE","subGroup":"Machine_Core","name":"Lò Gốm & Xưởng Đan Lát Tre Trúc","region":"ALL","unlockLevel":14,"unlockWave":2,"buyCostGold":2200,"baseSellGold":0,"growOrCraftMinutes":45,"inputIngredients":"Tre trúc, Lá sen, Lá cọ, Đất sét đáy ao","xpReward":70,"staminaDelta":0,"emoji":"🧺","tags":["MACHINE","CRAFT"],"description":"Đan Nón lá bài thơ, Rổ rá, Áo tơi lá cọ cấp phát bảo hộ cho 6 Nhân công."},
  {"id":"MAC_08","category":"MACHINE","subGroup":"Machine_Core","name":"Khung Cửi Dệt Lụa Tơ Tằm & May Mặc","region":"ALL","unlockLevel":15,"unlockWave":2,"buyCostGold":2800,"baseSellGold":0,"growOrCraftMinutes":60,"inputIngredients":"Kén tơ tằm, Lông cừu, Hoa cúc/Lá nhuộm","xpReward":90,"staminaDelta":0,"emoji":"🧵","tags":["MACHINE","SILK"],"description":"Dệt Áo cánh nâu, Áo bà ba và Đồng phục lụa Tân Châu/Hà Đông cho Nhân công & Tủ đồ."},
  {"id":"PROD_01","category":"RECIPE","subGroup":"Product_Basic","name":"Cơm Trắng Nóng Hổi","region":"ALL","unlockLevel":4,"unlockWave":1,"buyCostGold":12,"baseSellGold":11,"maxMarketGold":22,"growOrCraftMinutes":5,"yieldCount":1,"inputIngredients":"3 Lúa Nước","machineId":"MAC_02","recipe":[{"itemId":"CROP_01","qty":3}],"xpReward":3,"staminaDelta":5,"emoji":"🍚","tags":["MEAL","WORKER_FOOD"],"description":"Bếp Củi Quê Mẹ - Hồi +5 ⚡ hoặc +25 Độ No cho Nhân công Lán Thợ."},
  {"id":"PROD_02","category":"RECIPE","subGroup":"Product_Basic","name":"Khoai Lang & Ngô Nướng Bếp Than","region":"ALL","unlockLevel":5,"unlockWave":1,"buyCostGold":22,"baseSellGold":20,"maxMarketGold":40,"growOrCraftMinutes":10,"yieldCount":1,"inputIngredients":"1 Khoai Lang + 1 Ngô + 1 Hành","machineId":"MAC_02","recipe":[{"itemId":"CROP_06","qty":1},{"itemId":"CROP_03","qty":1},{"itemId":"CROP_04","qty":1}],"xpReward":6,"staminaDelta":9,"emoji":"🍠","tags":["MEAL","WORKER_FOOD"],"description":"Bếp Củi Quê Mẹ - Hồi +9 ⚡ hoặc +30 Độ No cho Nhân công."},
  {"id":"PROD_03","category":"RECIPE","subGroup":"Product_Basic","name":"Canh Cải Cá Rô Đồng","region":"ALL","unlockLevel":5,"unlockWave":1,"buyCostGold":62,"baseSellGold":52,"maxMarketGold":104,"growOrCraftMinutes":20,"yieldCount":1,"inputIngredients":"1 Cá Rô + 2 Cải Xanh + 1 Hành","machineId":"MAC_02","recipe":[{"itemId":"AQUA_01","qty":1},{"itemId":"CROP_05","qty":2},{"itemId":"CROP_04","qty":1}],"xpReward":11,"staminaDelta":16,"emoji":"🍲","tags":["MEAL","SOUP","WORKER_FOOD"],"description":"Món khoái khẩu của Chú Tư Cày (+16 ⚡ / +45 Độ No & +25% Tinh thần)."},
  {"id":"PROD_04","category":"RECIPE","subGroup":"Product_Basic","name":"Tép Đồng Rang Khế / Thịt Ba Chỉ","region":"ALL","unlockLevel":7,"unlockWave":1,"buyCostGold":74,"baseSellGold":60,"maxMarketGold":120,"growOrCraftMinutes":20,"yieldCount":1,"inputIngredients":"1 Tép Đồng + 1 Hành Ớt + 1 Mía","machineId":"MAC_02","recipe":[{"itemId":"AQUA_02","qty":1},{"itemId":"CROP_11","qty":1},{"itemId":"CROP_09","qty":1}],"xpReward":12,"staminaDelta":18,"emoji":"🦐","tags":["MEAL","WORKER_FOOD"],"description":"Món mặn đưa cơm tại Bếp Củi Quê Mẹ (+18 ⚡ / +50 Độ No Thợ)."},
  {"id":"PROD_05","category":"RECIPE","subGroup":"Product_Basic","name":"Đậu Phụ Làng Mơ Rán Giòn","region":"ALL","unlockLevel":8,"unlockWave":1,"buyCostGold":54,"baseSellGold":45,"maxMarketGold":90,"growOrCraftMinutes":25,"yieldCount":1,"inputIngredients":"3 Đậu Tương","machineId":"MAC_03","recipe":[{"itemId":"CROP_07","qty":3}],"xpReward":10,"staminaDelta":12,"emoji":"🧈","tags":["MEAL","WORKER_FOOD"],"description":"Lò Làm Đậu & Bánh (+12 ⚡ / +40 Độ No Thợ), dùng nấu Bún riêu cua."},
  {"id":"PROD_06","category":"RECIPE","subGroup":"Product_Basic","name":"Bánh Đa Vừng Nướng Quạt Than","region":"ALL","unlockLevel":9,"unlockWave":2,"buyCostGold":48,"baseSellGold":42,"maxMarketGold":84,"growOrCraftMinutes":20,"yieldCount":1,"inputIngredients":"2 Lúa + 1 Vừng Đen + 1 Khoai","machineId":"MAC_03","recipe":[{"itemId":"CROP_01","qty":2},{"itemId":"CROP_18","qty":1},{"itemId":"CROP_06","qty":1}],"xpReward":9,"staminaDelta":11,"emoji":"🍘","tags":["MEAL","WORKER_FOOD"],"description":"Món khoái khẩu của Cô Năm Thảo (+11 ⚡ / +35 Độ No Thợ)."},
  {"id":"PROD_07","category":"RECIPE","subGroup":"Product_Basic","name":"Bánh Cuốn Nóng Nhân Thịt","region":"ALL","unlockLevel":10,"unlockWave":2,"buyCostGold":110,"baseSellGold":88,"maxMarketGold":176,"growOrCraftMinutes":30,"yieldCount":1,"inputIngredients":"2 Lúa + 1 Thịt Heo + 1 Hành","machineId":"MAC_03","recipe":[{"itemId":"CROP_01","qty":2},{"itemId":"ANI_05","qty":1},{"itemId":"CROP_04","qty":1}],"xpReward":15,"staminaDelta":20,"emoji":"🥟","tags":["MEAL","WORKER_FOOD"],"description":"Món khoái khẩu của Dì Bảy Bếp (+20 ⚡ / +60 Độ No Thợ)."},
  {"id":"PROD_08","category":"RECIPE","subGroup":"Product_Basic","name":"Canh Bầu Nấu Tôm (\"Chồng Chan Vợ Húp\")","region":"ALL","unlockLevel":12,"unlockWave":2,"buyCostGold":90,"baseSellGold":74,"maxMarketGold":148,"growOrCraftMinutes":25,"yieldCount":1,"inputIngredients":"1 Bầu Sao + 1 Tép/Tôm + 1 Hành","machineId":"MAC_02","recipe":[{"itemId":"CROP_16","qty":1},{"itemId":"AQUA_02","qty":1},{"itemId":"CROP_04","qty":1}],"xpReward":14,"staminaDelta":19,"emoji":"🥣","tags":["MEAL","SOUP"],"description":"Món Giải Đố Ca Dao Ông Đồ (+19 ⚡ / +55 Độ No Thợ)."},
  {"id":"PROD_09","category":"RECIPE","subGroup":"Product_Basic","name":"Nước Mía Siêu Sạch Quất Tắc","region":"ALL","unlockLevel":12,"unlockWave":2,"buyCostGold":48,"baseSellGold":42,"maxMarketGold":84,"growOrCraftMinutes":15,"yieldCount":1,"inputIngredients":"2 Mía Tím","machineId":"MAC_04","recipe":[{"itemId":"CROP_09","qty":2}],"xpReward":9,"staminaDelta":12,"emoji":"🥤","tags":["DRINK"],"description":"Quán Nước Đầu Làng (+12 ⚡ / +15 Tinh Thần Thợ)."},
  {"id":"PROD_10","category":"RECIPE","subGroup":"Product_Basic","name":"Sữa Đậu Nành & Sữa Bắp Nóng","region":"ALL","unlockLevel":13,"unlockWave":2,"buyCostGold":60,"baseSellGold":52,"maxMarketGold":104,"growOrCraftMinutes":25,"yieldCount":1,"inputIngredients":"2 Đậu Tương + 1 Ngô + 1 Mía","machineId":"MAC_04","recipe":[{"itemId":"CROP_07","qty":2},{"itemId":"CROP_03","qty":1},{"itemId":"CROP_09","qty":1}],"xpReward":11,"staminaDelta":15,"emoji":"🥛","tags":["DRINK"],"description":"Quán Nước Đầu Làng (+15 ⚡ / +20 Tinh Thần Thợ)."},
  {"id":"PROD_11","category":"RECIPE","subGroup":"Product_Basic","name":"Trà Đá Chè Xanh & Kẹo Lạc","region":"ALL","unlockLevel":13,"unlockWave":2,"buyCostGold":98,"baseSellGold":82,"maxMarketGold":164,"growOrCraftMinutes":20,"yieldCount":1,"inputIngredients":"1 Chè Thái Nguyên + 1 Lạc + 1 Mía","machineId":"MAC_04","recipe":[{"itemId":"CROP_N02","qty":1},{"itemId":"CROP_10","qty":1},{"itemId":"CROP_09","qty":1}],"xpReward":15,"staminaDelta":18,"emoji":"🍵","tags":["DRINK"],"description":"Thưởng phụ cấp giải khát cho Nhân công (+18 ⚡ / +25 Tinh Thần Thợ)."},
  {"id":"PROD_12","category":"RECIPE","subGroup":"Product_Basic","name":"Ốc Bươu Hấp Sả Lá Chanh","region":"ALL","unlockLevel":14,"unlockWave":2,"buyCostGold":82,"baseSellGold":68,"maxMarketGold":136,"growOrCraftMinutes":30,"yieldCount":1,"inputIngredients":"1 Cua/Ốc + 1 Sả Ớt","machineId":"MAC_02","recipe":[{"itemId":"AQUA_03","qty":1},{"itemId":"CROP_11","qty":1}],"xpReward":13,"staminaDelta":18,"emoji":"🐚","tags":["MEAL"],"description":"Món bán chạy nhất tại Phiên Chợ Đêm cuối tuần (+18 ⚡ / +50 Độ No Thợ)."},
  {"id":"PROD_13","category":"RECIPE","subGroup":"Product_Mid","name":"Bún Riêu Cua Đồng Đậu Phụ","region":"ALL","unlockLevel":16,"unlockWave":3,"buyCostGold":186,"baseSellGold":155,"maxMarketGold":310,"growOrCraftMinutes":45,"yieldCount":1,"inputIngredients":"2 Lúa + 1 Cua Đồng + 1 Cà Chua + 1 Đậu Phụ","xpReward":28,"staminaDelta":28,"emoji":"🍜","tags":["MEAL","NOODLE"],"description":"Món khoái khẩu của Anh Sáu Kình Ao Cá (+28 ⚡ / +90 Độ No Thợ)."},
  {"id":"PROD_14","category":"RECIPE","subGroup":"Product_Mid","name":"Miến Lươn Nghệ An / Cháo Lươn","region":"ALL","unlockLevel":16,"unlockWave":3,"buyCostGold":144,"baseSellGold":122,"maxMarketGold":244,"growOrCraftMinutes":40,"yieldCount":1,"inputIngredients":"2 Khoai/Đậu + 1 Lươn Đồng + 1 Hành Ớt","xpReward":24,"staminaDelta":25,"emoji":"🍲","tags":["MEAL","NOODLE"],"description":"Quầy Bún Phở Gia Truyền (+25 ⚡ / +80 Độ No Thợ)."},
  {"id":"PROD_15","category":"RECIPE","subGroup":"Product_Mid","name":"Phở Bò Gia Truyền Hà Nội","region":"ALL","unlockLevel":17,"unlockWave":3,"buyCostGold":192,"baseSellGold":160,"maxMarketGold":320,"growOrCraftMinutes":50,"yieldCount":1,"inputIngredients":"2 Lúa + 1 Bò/Thịt + 1 Gừng Sả + 1 Hành","xpReward":30,"staminaDelta":30,"emoji":"🍜","tags":["MEAL","NOODLE","ROYAL"],"description":"Món khoái khẩu của Chú Tám Mộc (+30 ⚡ / +100 Độ No Thợ)."},
  {"id":"PROD_16","category":"RECIPE","subGroup":"Product_Mid","name":"Cá Lóc Nướng Trui Cuốn Lá Sen","region":"ALL","unlockLevel":18,"unlockWave":3,"buyCostGold":176,"baseSellGold":148,"maxMarketGold":296,"growOrCraftMinutes":40,"yieldCount":1,"inputIngredients":"1 Cá Lóc + 1 Lá Sen + 1 Hành Ớt","xpReward":26,"staminaDelta":26,"emoji":"🐟","tags":["MEAL"],"description":"Bếp Củi Quê Mẹ (+26 ⚡ / +85 Độ No Thợ)."},
  {"id":"PROD_17","category":"RECIPE","subGroup":"Product_Mid","name":"Dưa Cải & Cà Pháo Muối Chua","region":"ALL","unlockLevel":20,"unlockWave":3,"buyCostGold":62,"baseSellGold":55,"maxMarketGold":110,"growOrCraftMinutes":35,"yieldCount":1,"inputIngredients":"2 Cải Xanh + 1 Cà + 1 Ớt","xpReward":12,"staminaDelta":14,"emoji":"🥒","tags":["MEAL","PICKLE"],"description":"Xưởng Muối Dưa & Đồ Khô (+14 ⚡ / +35 Độ No Thợ)."},
  {"id":"PROD_18","category":"RECIPE","subGroup":"Product_Mid","name":"Bánh Chưng Xanh / Bánh Tét Tết","region":"ALL","unlockLevel":20,"unlockWave":5,"buyCostGold":180,"baseSellGold":155,"maxMarketGold":310,"growOrCraftMinutes":90,"yieldCount":1,"inputIngredients":"2 Nếp Cái + 1 Đậu Xanh + 1 Thịt Heo","xpReward":32,"staminaDelta":35,"emoji":"🟩","tags":["MEAL","ROYAL"],"description":"Thưởng Tết cho toàn bộ Lán Thợ và dâng lễ Miếu Thần Nông (+35 ⚡ / +100 Độ No)."},
  {"id":"PROD_N01","category":"RECIPE","subGroup":"Product_CrossRegion","name":"Cốm Làng Vòng Gói Lá Sen (Bắc)","region":"NORTH","unlockLevel":12,"unlockWave":2,"buyCostGold":88,"baseSellGold":80,"maxMarketGold":160,"growOrCraftMinutes":35,"yieldCount":1,"inputIngredients":"2 Nếp Non + 1 Lá Sen","machineId":"MAC_03","recipe":[{"itemId":"CROP_15","qty":2},{"itemId":"CROP_19","qty":1}],"xpReward":16,"staminaDelta":20,"emoji":"🌿","tags":["SWEET","NORTH_SPEC"],"description":"Quà biếu NPC tăng +60 Điểm Thân Mật & thưởng cho Dì Bảy Bếp."},
  {"id":"PROD_C01","category":"RECIPE","subGroup":"Product_CrossRegion","name":"Cà Phê Muối Cố Đô (Trung)","region":"CENTRAL","unlockLevel":15,"unlockWave":2,"buyCostGold":192,"baseSellGold":170,"maxMarketGold":340,"growOrCraftMinutes":30,"yieldCount":1,"inputIngredients":"1 Cà Phê (Trung) + 1 Sữa Bò + 1 Mía","machineId":"MAC_04","recipe":[{"itemId":"CROP_C05","qty":1},{"itemId":"ANI_07","qty":1},{"itemId":"CROP_09","qty":1}],"xpReward":28,"staminaDelta":25,"emoji":"☕","tags":["DRINK","CENTRAL_SPEC"],"description":"Tăng tốc chạy +15% trong 15 phút & hồi +30 Tinh Thần Thợ."},
  {"id":"PROD_S01","category":"RECIPE","subGroup":"Product_CrossRegion","name":"Bánh Pía Sầu Riêng Trứng Muối (Nam)","region":"SOUTH","unlockLevel":16,"unlockWave":3,"buyCostGold":232,"baseSellGold":205,"maxMarketGold":410,"growOrCraftMinutes":45,"yieldCount":1,"inputIngredients":"1 Sầu Riêng (Nam) + 1 Trứng Vịt (Nam) + 1 Đậu Xanh","xpReward":35,"staminaDelta":32,"emoji":"🥮","tags":["SWEET","SOUTH_SPEC"],"description":"Đặc sản bánh kẹo Nam Bộ bán chạy nhất Báo Chợ Phiên 3 Miền."},
  {"id":"PROD_19","category":"RECIPE","subGroup":"Product_CrossRegion","name":"Gỏi Gà Đông Tảo Măng Cụt (Bắc + Nam)","region":"ALL","unlockLevel":19,"unlockWave":3,"buyCostGold":248,"baseSellGold":220,"maxMarketGold":440,"growOrCraftMinutes":50,"yieldCount":1,"inputIngredients":"1 Gà Đông Tảo (Bắc) + 1 Măng Cụt (Nam) + 1 Hành Ớt","xpReward":38,"staminaDelta":35,"emoji":"🥗","tags":["MEAL","ROYAL"],"description":"Món Hot Trend kết hợp Gà tiến vua miền Bắc & Măng cụt miền Nam!"},
  {"id":"PROD_20","category":"RECIPE","subGroup":"Product_CrossRegion","name":"Bún Bò Huế Giò Heo Cay Nồng (Trung + Bắc)","region":"ALL","unlockLevel":19,"unlockWave":3,"buyCostGold":220,"baseSellGold":195,"maxMarketGold":390,"growOrCraftMinutes":55,"yieldCount":1,"inputIngredients":"2 Lúa + 1 Thịt Móng Cái (Bắc) + 1 Sả Tỏi Lý Sơn (Trung)","xpReward":35,"staminaDelta":34,"emoji":"🍜","tags":["MEAL","NOODLE","ROYAL"],"description":"Quầy Bún Phở Gia Truyền (+34 ⚡ / +100 Độ No Thợ)."},
  {"id":"PROD_21","category":"RECIPE","subGroup":"Product_CrossRegion","name":"Lẩu Cá Linh Bông Điên Điển (Nam + Trung)","region":"ALL","unlockLevel":20,"unlockWave":3,"buyCostGold":214,"baseSellGold":190,"maxMarketGold":380,"growOrCraftMinutes":60,"yieldCount":1,"inputIngredients":"1 Cá Linh (Nam) + 1 Bông Điên Điển (Nam) + 1 Khóm + 1 Ớt (Trung)","xpReward":36,"staminaDelta":35,"emoji":"🥘","tags":["MEAL","ROYAL"],"description":"Món đặc sản Mùa Nước Nổi thơm lừng."},
  {"id":"PROD_22","category":"RECIPE","subGroup":"Product_CrossRegion","name":"Cá Kho Tộ Vũ Đại (Giao Thoa 3 Miền)","region":"ALL","unlockLevel":22,"unlockWave":4,"buyCostGold":312,"baseSellGold":290,"maxMarketGold":580,"growOrCraftMinutes":120,"yieldCount":1,"inputIngredients":"1 Cá Trắm (Bắc) + 1 Tiêu/Tỏi (Trung) + 1 Dừa (Nam)","xpReward":55,"staminaDelta":45,"emoji":"🥘","tags":["MEAL","ROYAL"],"description":"Món Đại Tiệc kết hợp Đặc sản cả 3 Miền & Món khoái khẩu của Ông Quản Gia Cửu!"},
  {"id":"PROD_23","category":"RECIPE","subGroup":"Product_CrossRegion","name":"Chè Khúc Bạch Sầu Riêng Vải Thiều (3 Miền)","region":"ALL","unlockLevel":24,"unlockWave":4,"buyCostGold":348,"baseSellGold":320,"maxMarketGold":640,"growOrCraftMinutes":75,"yieldCount":1,"inputIngredients":"1 Vải Thiều (Bắc) + 1 Sầu Riêng (Nam) + 1 Sữa + 1 Hạt Sen","xpReward":62,"staminaDelta":42,"emoji":"🍨","tags":["SWEET","ROYAL"],"description":"Quán Nước Đầu Làng - Món tráng miệng Tiến Vua công đức Đình Làng Bậc 3."},
  {"id":"PROD_24","category":"RECIPE","subGroup":"Product_CrossRegion","name":"Chả Rươi Vỏ Quýt & Tôm Hùm Hấp Dừa (VIP 3 Miền)","region":"ALL","unlockLevel":27,"unlockWave":5,"buyCostGold":530,"baseSellGold":480,"maxMarketGold":960,"growOrCraftMinutes":150,"yieldCount":1,"inputIngredients":"1 Rươi (Bắc) + 1 Tôm Hùm (Trung) + 1 Dừa Sáp (Nam)","xpReward":85,"staminaDelta":60,"emoji":"🦞","tags":["MEAL","ROYAL"],"description":"Đỉnh cao ẩm thực Tiến Vua cuối game phục vụ Biệt Thự Đầm Sen Homestay!"},
  {"id":"CRAFT_01","category":"CRAFT_GEAR","subGroup":"Product_Craft","name":"Nón Lá Bài Thơ & Rổ Rá Tre (Đồ Thợ)","region":"ALL","unlockLevel":14,"unlockWave":2,"buyCostGold":96,"baseSellGold":85,"maxMarketGold":170,"growOrCraftMinutes":45,"yieldCount":1,"inputIngredients":"1 Dừa Xiêm (lá dừa) + 1 Sen (lá sen)","machineId":"MAC_07","recipe":[{"itemId":"CROP_24","qty":1},{"itemId":"CROP_19","qty":1}],"xpReward":20,"staminaDelta":0,"emoji":"👒","tags":["WORKER_GEAR"],"description":"Cấp phát cho Nhân công đội ngoài nắng (Độ bền 72h): Độ No hao chậm 25%."},
  {"id":"CRAFT_02","category":"CRAFT_GEAR","subGroup":"Product_Craft","name":"Áo Cánh Nâu & Áo Bà Ba Vải Thô (Đồ Thợ)","region":"ALL","unlockLevel":15,"unlockWave":2,"buyCostGold":120,"baseSellGold":110,"maxMarketGold":220,"growOrCraftMinutes":60,"yieldCount":1,"inputIngredients":"1 Kén Tằm + 1 Khoai Môn & Củ Sắn (nhuộm nâu)","machineId":"MAC_08","recipe":[{"itemId":"ANI_06","qty":1},{"itemId":"CROP_17","qty":1}],"xpReward":25,"staminaDelta":0,"emoji":"👚","tags":["WORKER_GEAR"],"description":"Quần áo lao động cấp phát cho Nhân công (Độ bền 72h): Độ No hao chậm 25%."},
  {"id":"CRAFT_03","category":"CRAFT_GEAR","subGroup":"Product_Craft","name":"Áo Tơi Lá Cọ & Ủng Lội Ruộng (Đồ Thợ)","region":"ALL","unlockLevel":18,"unlockWave":3,"buyCostGold":150,"baseSellGold":140,"maxMarketGold":280,"growOrCraftMinutes":75,"yieldCount":1,"inputIngredients":"2 Lá Dừa/Cọ + 1 Dây Mây","xpReward":28,"staminaDelta":0,"emoji":"🧥","tags":["WORKER_GEAR"],"description":"Trang bị cho Anh Sáu Kình (Độ bền 72h): 100% làm dưới mưa & -20% thời gian Vét Ao."},
  {"id":"CRAFT_04","category":"CRAFT_GEAR","subGroup":"Product_Craft","name":"Đồng Phục Lụa Tân Châu / Hà Đông (Đồ Thợ VIP)","region":"ALL","unlockLevel":24,"unlockWave":4,"buyCostGold":216,"baseSellGold":195,"maxMarketGold":390,"growOrCraftMinutes":120,"yieldCount":1,"inputIngredients":"2 Kén Tơ Tằm + 1 Hoa Cúc/Sen (Nhuộm)","xpReward":35,"staminaDelta":0,"emoji":"✨","tags":["WORKER_GEAR","ROYAL"],"description":"Đồng phục lụa cao cấp (Độ bền 72h): +25% tốc độ Thợ & +5% nhặt Vật tư Kho!"},
  {"id":"FASH_01","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 1 [Mũ]: Nón Lá Bài Thơ Huế (SR)","region":"CENTRAL","unlockLevel":5,"buyCostGold":600,"baseSellGold":300,"growOrCraftMinutes":0,"xpReward":25,"staminaDelta":0,"emoji":"👒","tags":["FASHION","SLOT_HAT"],"description":"+110 Điểm Phong Cách | Giảm 4% tiêu hao ⚡ khi khai hoang & vét bùn ao."},
  {"id":"FASH_02","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 2 [Tóc]: Trâm Cài Hoa Bưởi (SR)","region":"NORTH","unlockLevel":6,"buyCostGold":650,"baseSellGold":320,"growOrCraftMinutes":0,"xpReward":25,"staminaDelta":0,"emoji":"💇‍♀️","tags":["FASHION","SLOT_HAIR"],"description":"+95 Điểm Phong Cách | Tăng +15% Điểm Thân Mật khi tặng quà NPC."},
  {"id":"FASH_03","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 3 [Áo]: Áo Bà Ba Lụa Tân Châu (SR)","region":"SOUTH","unlockLevel":8,"buyCostGold":950,"baseSellGold":450,"growOrCraftMinutes":0,"xpReward":35,"staminaDelta":0,"emoji":"👚","tags":["FASHION","SLOT_TOP"],"description":"+150 Điểm Phong Cách | Tăng +8% XP khi thu hoạch Vườn, Ao, Chuồng."},
  {"id":"FASH_04","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 4 [Quần]: Quần Lĩnh Đen Hà Đông (R)","region":"NORTH","unlockLevel":8,"buyCostGold":700,"baseSellGold":350,"growOrCraftMinutes":0,"xpReward":25,"staminaDelta":0,"emoji":"👖","tags":["FASHION","SLOT_BOTTOM"],"description":"+100 Điểm Phong Cách | Tăng +10% tốc độ chạy trên bản đồ nông trại."},
  {"id":"FASH_05","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 5 [Giày]: Dép Tổ Ong Huyền Thoại (SSR)","region":"ALL","unlockLevel":10,"buyCostGold":2500,"baseSellGold":1200,"growOrCraftMinutes":0,"xpReward":80,"staminaDelta":0,"emoji":"👞","tags":["FASHION","SLOT_SHOES","ROYAL"],"description":"+220 Điểm Phong Cách | Tăng +25% tỷ lệ chạy thoát Chó Phú Quốc khi đi hái trộm!"},
  {"id":"FASH_06","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 6 [Mặt]: Kính Gọng Vàng Điền Chủ (SR)","region":"ALL","unlockLevel":12,"buyCostGold":850,"baseSellGold":400,"growOrCraftMinutes":0,"xpReward":30,"staminaDelta":0,"emoji":"👓","tags":["FASHION","SLOT_FACE"],"description":"+110 Điểm Phong Cách | Tăng +5% xác suất nấu ra món Mỹ Vị Tiến Vua ⭐⭐⭐."},
  {"id":"FASH_07","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 7 [Khuyên Tai]: Hoa Tai Ngọc Trai Sông (SR)","region":"ALL","unlockLevel":14,"buyCostGold":1200,"baseSellGold":600,"growOrCraftMinutes":0,"xpReward":45,"staminaDelta":0,"emoji":"👂","tags":["FASHION","SLOT_EARRING"],"description":"+130 Điểm Phong Cách | Tăng +6% Xu Vàng từ mọi Đơn hàng Hợp Tác Xã."},
  {"id":"FASH_08","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 8 [Khăn Cổ]: Khăn Rằn Nam Bộ (R)","region":"SOUTH","unlockLevel":7,"buyCostGold":550,"baseSellGold":270,"growOrCraftMinutes":0,"xpReward":20,"staminaDelta":0,"emoji":"🧣","tags":["FASHION","SLOT_NECK"],"description":"+90 Điểm Phong Cách | Giảm 15% thời gian chờ múc nước Giếng Làng."},
  {"id":"FASH_09","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 9 [Vòng Tay]: Lắc Bạc Chạm Hoa Sen (SR)","region":"ALL","unlockLevel":15,"buyCostGold":1100,"baseSellGold":550,"growOrCraftMinutes":0,"xpReward":40,"staminaDelta":0,"emoji":"⌚","tags":["FASHION","SLOT_WRIST"],"description":"+115 Điểm Phong Cách | Tăng +4% cơ hội rơi Gỗ Lim/Ngói Đỏ khi thu hoạch."},
  {"id":"FASH_10","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 10 [Nhẫn]: Nhẫn Ngọc Bích Gia Truyền (SSR)","region":"ALL","unlockLevel":18,"buyCostGold":2800,"baseSellGold":1400,"growOrCraftMinutes":0,"xpReward":90,"staminaDelta":0,"emoji":"💍","tags":["FASHION","SLOT_RING","ROYAL"],"description":"+210 Điểm Phong Cách | Tăng +10% cơ hội nổ Nông Sản Hoàng Kim ⭐."},
  {"id":"FASH_11","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 11 [Cầm Tay]: Đàn Tính Tây Bắc & Quạt Lụa (SR)","region":"NORTH","unlockLevel":16,"buyCostGold":1400,"baseSellGold":700,"growOrCraftMinutes":0,"xpReward":50,"staminaDelta":0,"emoji":"🪕","tags":["FASHION","SLOT_HANDHELD"],"description":"+140 Điểm Phong Cách | Mở khóa điệu múa dân gian khi dự Hội Làng."},
  {"id":"FASH_12","category":"FASHION","subGroup":"Fashion_12Slots","name":"Slot 12 [Hào Quang]: Đom Đóm Đêm Trăng & Hoa Đào (SSR)","region":"ALL","unlockLevel":20,"buyCostGold":3600,"baseSellGold":1800,"growOrCraftMinutes":0,"xpReward":120,"staminaDelta":0,"emoji":"✨","tags":["FASHION","SLOT_AURA","ROYAL"],"description":"+260 Điểm Phong Cách | Hào quang đom đóm bay quanh nhân vật cả ngày lẫn đêm!"},
  {"id":"WORK_01","category":"WORKER","subGroup":"Hired_Worker","name":"Chú Tư Cày (Thợ Làm Vườn & Trồng Cây)","region":"ALL","unlockLevel":13,"unlockWave":2,"buyCostGold":200,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"Lương 200 Xu/ngày + 60 Độ No + Áo Nón","xpReward":50,"staminaDelta":0,"emoji":"👨‍🌾","tags":["WORKER"],"description":"Tự động Tưới nước + Thu hoạch Vườn vào Giỏ Thợ (chờ 5 phút sau khi chín; người chơi tự gieo)."},
  {"id":"WORK_02","category":"WORKER","subGroup":"Hired_Worker","name":"Cô Năm Thảo (Người Chăn Nuôi & Xay Cám)","region":"ALL","unlockLevel":15,"unlockWave":2,"buyCostGold":275,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"Lương 275 Xu/ngày + 75 Độ No + Áo Khăn","xpReward":65,"staminaDelta":0,"emoji":"👩‍🌾","tags":["WORKER"],"description":"Tự động Xay cám + Cho Chuồng ăn + Thu Trứng/Sữa/Kén Tơ + Phân Hữu Cơ."},
  {"id":"WORK_03","category":"WORKER","subGroup":"Hired_Worker","name":"Anh Sáu Kình (Thợ Chăm Ao Cá & Vét Bùn)","region":"ALL","unlockLevel":18,"unlockWave":3,"buyCostGold":1500,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"Lương 1500 Xu/ngày + 90 Độ No + Áo Tơi Ủng","xpReward":80,"staminaDelta":0,"emoji":"🎣","tags":["WORKER"],"description":"Tự động Ủ mồi + Nuôi Ao + Kéo lưới + Vét Bùn Đáy Ao (Miễn phí ⚡ cho chủ nhà!)."},
  {"id":"WORK_04","category":"WORKER","subGroup":"Hired_Worker","name":"Dì Bảy Bếp (Đầu Bếp Phụ & Nấu Cơm Thợ)","region":"ALL","unlockLevel":20,"unlockWave":3,"buyCostGold":2000,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"Lương 2000 Xu/ngày + 100 Độ No + Tạp Dề","xpReward":100,"staminaDelta":0,"emoji":"👩‍🍳","tags":["WORKER"],"description":"Tự động chạy 8 Nhà máy + Nấu cơm dọn lên Bàn Ăn Lán Thợ cho cả đội."},
  {"id":"WORK_05","category":"WORKER","subGroup":"Hired_Worker","name":"Chú Tám Mộc (Thợ Vườn Cây Lâu Năm & Đan Lát)","region":"ALL","unlockLevel":22,"unlockWave":4,"buyCostGold":2600,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"Lương 2600 Xu/ngày + 120 Độ No + Áo Chàm","xpReward":120,"staminaDelta":0,"emoji":"🪓","tags":["WORKER"],"description":"Tự động Bón Bùn Phù Sa + Thu 18 Cây Lâu Năm + Cưa cây già & đan Nón lá."},
  {"id":"WORK_06","category":"WORKER","subGroup":"Hired_Worker","name":"Ông Quản Gia Cửu (Tổng Quản Điền Trang VIP)","region":"ALL","unlockLevel":25,"unlockWave":5,"buyCostGold":3500,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"Lương 3500 Xu/ngày (Miễn phí với Thẻ Tháng VIP)","xpReward":150,"staminaDelta":0,"emoji":"👴","tags":["WORKER","ROYAL"],"description":"Điều phối toàn bộ 5 thợ + Tự phát lương/cơm/áo + Đóng thùng Tàu Hỏa Bắc Nam."},
  {"id":"BM_BOOM_01","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Thương Lái Đột Xuất: Cơn Sốt Nông Sản (09:00 & 20:00)","region":"ALL","unlockLevel":9,"buyCostGold":0,"baseSellGold":0,"growOrCraftMinutes":180,"inputIngredients":"Mỗi nhà 1 mặt hàng ngẫu nhiên giá 1.5x -> 3.0x Base","xpReward":25,"staminaDelta":0,"emoji":"🚚","tags":["BENCHMARK","TRADE"],"description":"Bạn bè sang bán ké (Tối đa 20 món/người) -> Chủ nhà nhận +5% Hoa Hồng & Điểm Nghĩa Xóm."},
  {"id":"BM_DINH_01","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Trùng Tu Đình Làng Bậc 1: Cổng Tam Quan","region":"ALL","unlockLevel":11,"buyCostGold":5000,"baseSellGold":0,"growOrCraftMinutes":0,"inputIngredients":"50 Lúa + 30 Ngô + 10 Gỗ Lim","xpReward":150,"staminaDelta":0,"emoji":"⛩️","tags":["BENCHMARK","COMMUNITY"],"description":"Mở khóa Gánh Hàng Rong ghé thăm x2 lần/ngày + Thưởng 20 💎 Ngọc."},
  {"id":"BM_DINH_02","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Trùng Tu Đình Làng Bậc 2: Sân Đình & Thủy Đình","region":"ALL","unlockLevel":16,"buyCostGold":15000,"baseSellGold":0,"growOrCraftMinutes":0,"inputIngredients":"10 Vải + 10 Cà Phê + 10 Sầu Riêng + 15 Ngói","xpReward":350,"staminaDelta":0,"emoji":"🏮","tags":["BENCHMARK","COMMUNITY"],"description":"Mở khóa Đập Niêu Gacha & Sân Thi Duyên Dáng Làng Quê + Thưởng 50 💎 Ngọc."},
  {"id":"BM_DINH_03","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Trùng Tu Đình Làng Bậc 3: Đại Đình & Bia Đá Công Đức","region":"ALL","unlockLevel":23,"buyCostGold":50000,"baseSellGold":0,"growOrCraftMinutes":0,"inputIngredients":"5 Cá Kho Vũ Đại + 5 Chè Khúc Bạch + 5 Lụa Tơ Tằm","xpReward":800,"staminaDelta":0,"emoji":"🏛️","tags":["BENCHMARK","COMMUNITY","ROYAL"],"description":"Khắc tên lên Bia Đá Công Đức + Buff vĩnh viễn +5% Sản lượng Toàn Trang Trại!"},
  {"id":"BM_TOTEM_01","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Miếu Thần Nông: Quẻ Đại Cát Mùa Vụ","region":"ALL","unlockLevel":8,"buyCostGold":80,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"Dâng lễ mỗi sáng: 1 Trái Cây Tươi","xpReward":15,"staminaDelta":0,"emoji":"🙏","tags":["BENCHMARK","TOTEM"],"description":"Tăng +20% tỷ lệ rớt Nông sản Hoàng Kim ⭐ trong 24h."},
  {"id":"BM_TOTEM_02","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Miếu Thần Nông: Quẻ Tài Lộc Chợ Phiên","region":"ALL","unlockLevel":8,"buyCostGold":80,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"Dâng lễ mỗi sáng: 1 Bánh Chưng / Xôi","xpReward":15,"staminaDelta":0,"emoji":"🧧","tags":["BENCHMARK","TOTEM"],"description":"Tăng +10% Xu từ mọi Đơn hàng Hợp Tác Xã trong 24h."},
  {"id":"BM_TOTEM_03","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Miếu Thần Nông: Quẻ An Ninh Thôn Xóm","region":"ALL","unlockLevel":8,"buyCostGold":80,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"Dâng lễ mỗi sáng: 1 Cơm Trắng + 1 Trứng Gà","xpReward":15,"staminaDelta":0,"emoji":"🛡️","tags":["BENCHMARK","TOTEM"],"description":"Chó Phú Quốc & Ngỗng tăng +15% tỷ lệ bắt trộm trong 24h."},
  {"id":"BM_TOTEM_04","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Miếu Thần Nông: Quẻ Gia Nhân Hăng Say","region":"ALL","unlockLevel":14,"buyCostGold":80,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"Dâng lễ mỗi sáng: 1 Ấm Trà Đá Chè Xanh","xpReward":15,"staminaDelta":0,"emoji":"💪","tags":["BENCHMARK","TOTEM"],"description":"Toàn bộ Nhân công Lán Thợ giảm 30% tốc độ đói bụng trong 24h."},
  {"id":"BM_DERBY_01","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Hội Làng Đua Thuyền Rồng Hợp Tác Xã (Thứ 6 - CN)","region":"ALL","unlockLevel":13,"buyCostGold":0,"baseSellGold":0,"growOrCraftMinutes":4320,"inputIngredients":"5 Nhiệm vụ Chèo Thuyền/tuần (+50m -> +150m)","xpReward":200,"staminaDelta":0,"emoji":"🚣","tags":["BENCHMARK","GUILD"],"description":"Top 3 Hợp Tác Xã nhận Cúp Vàng Đình Làng + 100 💎 Ngọc + Giống Đột Biến."},
  {"id":"BM_FASHION_01","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Hội Thi Thời Trang \"Duyên Dáng Làng Quê\" Hàng Tuần","region":"ALL","unlockLevel":10,"buyCostGold":500,"baseSellGold":0,"growOrCraftMinutes":10080,"inputIngredients":"Phối 12 Slots theo Chủ đề Tuần","xpReward":100,"staminaDelta":0,"emoji":"👑","tags":["BENCHMARK","FASHION"],"description":"Top 3 dựng Tượng Đồng tại Cổng Chợ 7 ngày + Vương Miện SSR + 150 💎 Ngọc."},
  {"id":"BM_HOME_01","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Khu Du Lịch Sinh Thái Homestay Cấp 1 (Nhà Sàn Tre)","region":"ALL","unlockLevel":26,"buyCostGold":45000,"baseSellGold":650,"growOrCraftMinutes":360,"inputIngredients":"Phục vụ 2 Món Đặc Sản + 500 Mỹ Quan","xpReward":90,"staminaDelta":0,"emoji":"🏡","tags":["BENCHMARK","HOMESTAY"],"description":"Đón 2 Khách Thành Phố: Nhận +650 🪙, +20 Danh Vọng & 10% rớt Quà Phố Thị."},
  {"id":"BM_HOME_02","category":"BENCHMARK_FEATURE","subGroup":"Benchmark_Feature","name":"Khu Du Lịch Sinh Thái Homestay Cấp 2 (Biệt Thự Đầm Sen)","region":"ALL","unlockLevel":30,"buyCostGold":120000,"baseSellGold":1600,"growOrCraftMinutes":360,"inputIngredients":"Phục vụ 4 Món Đại Tiệc 3 Miền + 1200 Mỹ Quan","xpReward":220,"staminaDelta":0,"emoji":"🏯","tags":["BENCHMARK","HOMESTAY","ROYAL"],"description":"Đón 4 Khách VIP: Nhận +1,600 🪙, +50 Danh Vọng & 25% rớt Rương Thời Trang SSR."},
  {"id":"NEW_EXP_01","category":"BENCHMARK_FEATURE","subGroup":"New_Feature_Proposal","name":"Thám Hiểm Rừng Trúc & Bãi Bồi Ven Sông","region":"ALL","unlockLevel":11,"buyCostGold":0,"baseSellGold":45,"maxMarketGold":90,"growOrCraftMinutes":0,"yieldCount":3,"inputIngredients":"Tốn 5 -> 15 ⚡ Năng lượng / lần","xpReward":20,"staminaDelta":-6,"emoji":"🎋","tags":["EXPEDITION","STAMINA_SINK"],"description":"Thu Măng Rừng, Đất Sét, Phấn Hoa Đột Biến & Mảnh Cổ Vật Đáy Ao (+5 💎)."},
  {"id":"NEW_NIGHT_01","category":"BENCHMARK_FEATURE","subGroup":"New_Feature_Proposal","name":"Chợ Đêm & Quầy Ẩm Thực Đường Phố (Tối Thứ 7 & CN)","region":"ALL","unlockLevel":15,"buyCostGold":1000,"baseSellGold":1040,"growOrCraftMinutes":180,"inputIngredients":"Mở quầy 19:00 - 23:00 bán Món Ăn theo Combo","xpReward":150,"staminaDelta":0,"emoji":"🏮","tags":["NIGHT_MARKET","MINIGAME"],"description":"Bán trực tiếp Món Ăn với giá x1.8 Base (Miễn thuế 0%) + Thưởng Vé Số & Ngọc!"},
  {"id":"NEW_GUEST_01","category":"BENCHMARK_FEATURE","subGroup":"New_Feature_Proposal","name":"Cột Mốc Check-in & Sổ Lưu Bút Cổng Làng","region":"ALL","unlockLevel":7,"buyCostGold":800,"baseSellGold":0,"growOrCraftMinutes":0,"inputIngredients":"Khách sang thăm nhà bấm Ký Lưu Bút","xpReward":10,"staminaDelta":0,"emoji":"📖","tags":["SOCIAL","GUESTBOOK"],"description":"Chủ nhà nhận +10 Điểm Mỹ Quan/khách + 20 🪙; Khách ký nhận +15 🪙 + 3 XP."},
  {"id":"NEW_RELIEF_01","category":"BENCHMARK_FEATURE","subGroup":"New_Feature_Proposal","name":"Sự Kiện \"Lá Lành Đùm Lá Rách\" (Cứu Trợ Sau Mưa Bão)","region":"ALL","unlockLevel":9,"buyCostGold":0,"baseSellGold":0,"growOrCraftMinutes":120,"inputIngredients":"Bạn bè bấm Dựng Lại Giàn Giúp (0 ⚡)","xpReward":30,"staminaDelta":0,"emoji":"🤝","tags":["SOCIAL","WEATHER"],"description":"Cây hồi phục ngay + Tăng 20% sản lượng; Bạn bè giúp nhận +30 🪙 + 2 Điểm Nghĩa Xóm."},
  {"id":"NEW_HEIR_01","category":"BENCHMARK_FEATURE","subGroup":"New_Feature_Proposal","name":"Lễ Cưới Quê & Truyền Nghề Con Cái (\"Gia Bảo Truyền Đời\")","region":"ALL","unlockLevel":28,"buyCostGold":50000,"baseSellGold":0,"growOrCraftMinutes":1440,"inputIngredients":"10 Tim NPC + 10 Buồng Cau Trầu + Nhẫn Cưới Vàng","xpReward":500,"staminaDelta":30,"emoji":"💒","tags":["SOCIAL","MARRIAGE","ROYAL"],"description":"Bạn đời nấu Mâm Cơm Sáng (+30 ⚡/ngày) + Con lớn phụ thu hoạch miễn phí 1 khu vực!"},
  {"id":"DEF_01","category":"DEFENSE","subGroup":"Defense","name":"Bù Nhìn Rơm Đội Nón","region":"ALL","unlockLevel":7,"buyCostGold":500,"baseSellGold":0,"growOrCraftMinutes":0,"inputIngredients":"2 Rơm + 1 Tre","xpReward":10,"staminaDelta":0,"emoji":"🎃","tags":["DEFENSE"],"description":"20% xác suất làm giật mình kẻ trộm vườn và bảo vệ lúa khỏi chim sẻ."},
  {"id":"TRAP_01","category":"DEFENSE","subGroup":"Defense","name":"Bẫy Vỏ Chuối / Hố Bùn Ao","region":"ALL","unlockLevel":10,"buyCostGold":25,"baseSellGold":0,"growOrCraftMinutes":0,"inputIngredients":"1 Vỏ Chuối + 1 Bùn Ao","xpReward":5,"staminaDelta":0,"emoji":"🍌","tags":["DEFENSE","TRAP"],"description":"100% chặn 1 lần trộm trên cây VIP + Trừ 40 Xu ví kẻ trộm chuyển cho chủ nhà."},
  {"id":"IAP_01","category":"IAP","subGroup":"IAP_Pack","name":"Gói Về Quê Lập Nghiệp (Starter Pack - 19.000đ)","region":"ALL","unlockLevel":1,"buyCostGold":19000,"baseSellGold":0,"growOrCraftMinutes":0,"inputIngredients":"19.000 VNĐ (Giới hạn 1 lần)","xpReward":50,"staminaDelta":0,"emoji":"🌱","tags":["IAP"],"description":"Nhận 120 💎 Ngọc + 3,000 🪙 Xu Vàng + 🐕 Chó Phú Quốc + Áo Bà Ba Đỏ."},
  {"id":"IAP_02","category":"IAP","subGroup":"IAP_Pack","name":"Thẻ Tháng Bác Nông Dân Mẫu Mực (79.000đ)","region":"ALL","unlockLevel":1,"buyCostGold":79000,"baseSellGold":0,"growOrCraftMinutes":43200,"inputIngredients":"79.000 VNĐ / 30 Ngày","xpReward":100,"staminaDelta":40,"emoji":"🌾","tags":["IAP","VIP"],"description":"750 💎 + 1,200 ⚡ + Miễn Quảng Cáo + Miễn phí 100% Lương Quản Gia WORK_06 suốt 30 ngày!"},
  {"id":"IAP_03","category":"IAP","subGroup":"IAP_Pack","name":"Sổ Tay Mùa Vụ (Season Pass - 99.000đ)","region":"ALL","unlockLevel":5,"buyCostGold":99000,"baseSellGold":0,"growOrCraftMinutes":43200,"inputIngredients":"99.000 VNĐ / Mùa 30 Ngày","xpReward":150,"staminaDelta":0,"emoji":"🏮","tags":["IAP","PASS"],"description":"400 💎 + 25,000 🪙 + Bộ Thời Trang Lễ Hội (SR) + Skin Nhà Chính & Lán Thợ."},
  {"id":"IAP_04","category":"IAP","subGroup":"IAP_Pack","name":"Quỹ Khuyến Nông Trưởng Thành (Growth Fund - 149.000đ)","region":"ALL","unlockLevel":1,"buyCostGold":149000,"baseSellGold":0,"growOrCraftMinutes":0,"inputIngredients":"149.000 VNĐ (Giới hạn 1 lần)","xpReward":200,"staminaDelta":0,"emoji":"📈","tags":["IAP","FUND"],"description":"Nhận tổng cộng 1,750 💎 Ngọc giải ngân theo các mốc từ Level 5 đến Level 30."},
];

export const CROP_SEASONS: Readonly<Record<string, readonly Season[]>> = {
  "CROP_01": [
    "XUAN",
    "HA",
    "THU"
  ],
  "CROP_02": [
    "XUAN",
    "HA",
    "THU"
  ],
  "CROP_03": [
    "XUAN",
    "THU",
    "DONG"
  ],
  "CROP_04": [
    "XUAN",
    "THU",
    "DONG"
  ],
  "CROP_05": [
    "XUAN",
    "THU",
    "DONG"
  ],
  "CROP_06": [
    "THU",
    "DONG"
  ],
  "CROP_07": [
    "XUAN",
    "HA",
    "DONG"
  ],
  "CROP_08": [
    "XUAN",
    "HA",
    "THU"
  ],
  "CROP_09": [
    "XUAN",
    "HA"
  ],
  "CROP_10": [
    "XUAN",
    "HA"
  ],
  "CROP_11": [
    "XUAN",
    "HA",
    "THU"
  ],
  "CROP_12": [
    "HA",
    "THU"
  ],
  "CROP_13": [
    "XUAN",
    "THU",
    "DONG"
  ],
  "CROP_14": [
    "XUAN",
    "HA"
  ],
  "CROP_15": [
    "HA",
    "THU"
  ],
  "CROP_16": [
    "XUAN",
    "HA",
    "THU"
  ],
  "CROP_17": [
    "XUAN",
    "HA"
  ],
  "CROP_18": [
    "HA"
  ],
  "CROP_19": [
    "XUAN",
    "HA"
  ],
  "CROP_20": [
    "XUAN",
    "HA"
  ],
  "CROP_21": [
    "HA",
    "THU"
  ],
  "CROP_22": [
    "HA",
    "THU"
  ],
  "CROP_23": [
    "XUAN",
    "HA",
    "THU",
    "DONG"
  ],
  "CROP_24": [
    "XUAN",
    "HA",
    "THU",
    "DONG"
  ],
  "CROP_25": [
    "XUAN",
    "HA",
    "THU",
    "DONG"
  ],
  "CROP_26": [
    "XUAN",
    "HA",
    "THU",
    "DONG"
  ],
  "CROP_27": [
    "XUAN",
    "HA",
    "THU",
    "DONG"
  ],
  "CROP_28": [
    "XUAN",
    "HA",
    "THU",
    "DONG"
  ],
  "CROP_29": [
    "XUAN",
    "HA",
    "THU",
    "DONG"
  ],
  "CROP_30": [
    "XUAN",
    "HA",
    "THU",
    "DONG"
  ],
  "CROP_N01": [
    "THU",
    "DONG"
  ],
  "CROP_C01": [
    "THU",
    "DONG"
  ],
  "CROP_S01": [
    "HA",
    "THU"
  ],
  "CROP_N02": [
    "XUAN",
    "HA",
    "THU"
  ],
  "CROP_C02": [
    "HA",
    "THU"
  ],
  "CROP_S02": [
    "XUAN",
    "HA"
  ],
  "CROP_N03": [
    "HA"
  ],
  "CROP_C03": [
    "XUAN",
    "HA",
    "THU"
  ],
  "CROP_S03": [
    "HA"
  ],
  "CROP_N04": [
    "HA",
    "THU"
  ],
  "CROP_C04": [
    "THU",
    "DONG"
  ],
  "CROP_S04": [
    "XUAN",
    "DONG"
  ],
  "CROP_N05": [
    "DONG"
  ],
  "CROP_C05": [
    "THU",
    "DONG"
  ],
  "CROP_S05": [
    "HA"
  ],
  "CROP_MUT_01": [
    "XUAN",
    "THU"
  ],
  "CROP_MUT_02": [
    "HA"
  ],
  "CROP_MUT_03": [
    "DONG"
  ]
};
