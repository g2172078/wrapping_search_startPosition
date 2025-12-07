import cv2
import numpy as np
import math


while_count = 0
clear_checker = 0
# scale_facter =1.9391

# 商品の寸法サイズ
# y = 11.3*10*scale_facter  # 幅
# z = 6.9*10*scale_facter  # 高さ
# x = 18.7*10*scale_facter  # 2つ目の長方形の高さ

x = 100
y = 60
z = 130

# プロジェクター解像度に合わせてキャンバスのサイズを設定
projector_width = 2736  # プロジェクターの幅
projector_height = 1824  # プロジェクターの高さ

# window_width = 1000
# window_height = 800


while True:

    while_count += 1

    if while_count == 1:
        #包装紙の縦横の長さ
        paperX = 344
        paperY = 490
        # 包装紙の描画開始位置(回転前)
        paperStartPointsX = 0
        paperStartPointsY = 100

    elif while_count == 2:
        paperX = 490
        paperY = 675
        #包装紙の描画開始位置(回転前)
        paperStartPointsX = -395
        paperStartPointsY = -250
        
    else:
        paperX = 690
        paperY = 970
        #包装紙の描画開始位置(回転前)
        paperStartPointsX = -640
        paperStartPointsY = -650
    
    # paperX = 760
    # paperY = 1120
    # #包装紙の描画開始位置(回転前)
    # paperStartPointsX = -740
    # paperStartPointsY = -700


    # 展開図作成に使う描画初期位置
    startPoint1_X = 0
    startPoint1_Y = 0

    # 横の探索回数(縦の探索は無限ループにしており、終了条件によって終了するため、探索回数を設定の必要はない)
    # 縦(斜め上)への移動幅、横への移動幅は、設定可能(包装紙のサイズによって変更必要)
    yoko_roop = x
    yoko_roop = int(yoko_roop)



    # 斜めに移動させたい距離 
    naname_distance = 1 
    #横に移動させたい距離
    yoko_distance = 1

    # correct_closest_point周辺の座標数をカウントするために範囲を指定
    threshold_distance = 5  # 範囲を5ピクセルに設定

    min_threshold_distance=3
    max_threshold_distance=5


    #回転後のpaper(包装紙)の角座標を格納するリスト
    rotated_PaperPoints_list=[]

    #変化量（平行移動させたいときに使う）
    # change_x = 0
    # change_y = 0

    # 条件を満たすstartPoint1_X,startPoint1_Yの座標を保存するリスト
    correct_list=[]

    # キャンバスの作成（プロジェクターで表示する画像）
    canvas = np.ones((projector_height, projector_width, 3), dtype=np.uint8) * 255  # 白背景

    # ウィンドウの作成
    cv2.namedWindow('Projector Window', cv2.WINDOW_NORMAL)  # ウィンドウを作成
    cv2.setWindowProperty('Projector Window', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    # cv2.resizeWindow('Projector Window', window_width, window_height)  # サイズを指定

    # 四角形の頂点座標を指定
    rect_points = np.array([[paperStartPointsX, paperStartPointsY], [paperStartPointsX+paperX, paperStartPointsY], [paperStartPointsX+paperX, paperStartPointsY+paperY], [paperStartPointsX, paperStartPointsY+paperY]])


    # 回転の中心を計算
    # center = np.mean(rect_points, axis=0)  # 中心座標 
    center= rect_points[2]

    # 回転角度をラジアンに変換
    # angle = math.atan(-(paperX / paperY))
    angle=0
    angle = -math.atan(paperX / paperY) - (math.pi / 2)

    # 回転行列を作成
    rotation_matrix = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])

    # 四角形の各頂点を回転
    rotated_points = np.dot(rect_points - center, rotation_matrix) + center

    # 四角形を移動（例: x方向に100, y方向に50ピクセル移動）
    # translation_vector = np.array([0, -80])
    # translation_vector = 0
    # moved_points = rotated_points + translation_vector

    # int型に変換（cv2.polylinesはintが必要）
    rotated_points = rotated_points.astype(int)



    # 回転した四角形を描画
    # cv2.polylines(canvas, [rotated_points], isClosed=True, color=(0, 0, 0), thickness=5)
    cv2.polylines(canvas, [np.round(rotated_points).astype(int)], isClosed=True, color=(0, 0, 0), thickness=5)

    
    # 回転後の座標を出力
    print("回転後の座標：")
    for i, point in enumerate(rotated_points):
        # 座標をリストに追加
        rotated_PaperPoints_list.append(point)
        print(f"Point {i + 1}: {point}")
        cv2.circle(canvas, tuple(point), 2, (0, 0, 255), -1)  # 赤色の点


    ############################START POSITIONの説明（ウィンドウの左上に表示）
    # 青で長方形を塗りつぶし
    cv2.rectangle(canvas, (1160,260), (1230,300), (255, 0, 0), -1)  # -1は塗りつぶし

    # テキストを表示
    text_position = (1240, 300)  # 長方形の右横にテキストを配置
    cv2.putText(canvas, 'START_POSITION', text_position, cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3, cv2.LINE_AA)


    ###############################展開図が包装紙の中に納まるか探索#######################

    #回転させたときの、包装紙の一番下の点(包装紙作成時の3つ目の点がある座標)
    # 回転後の包装紙の一番下の角の座標をstartPoint1_XとstartPoint1_Yに分けて格納している。
    startPoint1_X,startPoint1_Y = rotated_PaperPoints_list[2]

    # startPoint1_Xを初期位置に移動 
    # startPoint1_X+xの値が包装紙の境界線上にならないように、15px右側に寄せた値を初期位置としている。
    startPoint1_Y = startPoint1_Y - x +1
    startPoint1_X_initial = startPoint1_X
    startPoint1_Y_initial = startPoint1_Y

    # cv2.circle(canvas, (startPoint1_X, startPoint1_Y), 8, (0, 0, 0), -1)  # 赤色の点




    # 上記のangleに対して直角な角度にangleを書き換える
    # angle = angle+math.pi / 2
    angle = -math.atan(paperX / paperY) - (math.pi / 2)- (math.pi / 2)- (math.pi / 2)
    # 移動量を定義（この値を調整して移動の大きさを決める）
    # yoko_distance = 20

    # angle に基づいて x と y の移動量を計算
    dx = naname_distance * math.cos(angle)  # x方向の移動量
    dy = naname_distance * math.sin(angle)  # y方向の移動量

    # rotated_PaperPoints_list[2] の x と y を取得

    # # x と y にそれぞれ移動量を足して新しい座標を計算
    # startPoint1_X = startPoint1_X + dx
    # startPoint1_Y = startPoint1_Y - dy  # 画面の座標系では y は下方向が正なので、上に動かすためにマイナスする

    # startPoint1_X = int(startPoint1_X)
    # startPoint1_Y = int(startPoint1_Y)

    # cv2.circle(canvas, (startPoint1_X, startPoint1_Y), 8, (0, 0, 0), -1)  # 黒色の点

    naname_roop_count = 0

    # 25は包装紙の斜めの探索回数
    # result6がfalseの場合に探索終了だけだと、描画開始初期位置の際に、result6が包装紙外(false)である可能性があるため、roop_count < 25という条件もつけてある。
    while True:
        naname_roop_count+=1
        for j in range(yoko_roop):
            #######横の探索############
            ######展開図の各座標
            startPoint1=[startPoint1_X,startPoint1_Y]
            startPoint2=[startPoint1_X-z,startPoint1_Y]
            startPoint4=[startPoint1_X,startPoint1_Y+x]
            startPoint6=[startPoint1_X+y,startPoint1_Y]
            startPoint13=[startPoint1_X+y+z+y,startPoint1_Y+x+z]
            startPoint14=[startPoint1_X+y+z,startPoint1_Y+x+z]
            startPoint15=[startPoint1_X+y+z+y+z,startPoint1_Y]
            startPoint16=[startPoint1_X+y+z+y+z,startPoint1_Y+x]


            pt1 = (int(startPoint1[0]), int(startPoint1[1]))
            pt2 = (int(startPoint2[0]), int(startPoint2[1]))
            pt13 = (int(startPoint13[0]), int(startPoint13[1]))
            pt14 = (int(startPoint14[0]), int(startPoint14[1]))
            pt15 = (int(startPoint15[0]), int(startPoint15[1]))
            pt16 = (int(startPoint16[0]), int(startPoint16[1]))
            pt4 = (int(startPoint4[0]), int(startPoint4[1]))
            pt6 = (int(startPoint6[0]), int(startPoint6[1]))

            # 判定に必要な点だけ判定
            # result1 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint1), False)
            # result2 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint2), False)
            # result13 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint13), False)
            # result14 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint14), False)
            # result15 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint15), False)
            # result16 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint16), False)
            # result4 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint4), False)
            # # result6は1個目のループの終了条件で使うため、内部か判定している。
            # result6 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint6), False)

            result1 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), pt1, False)
            result2 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), pt2, False)
            result13 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), pt13, False)
            result14 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), pt14, False)
            result15 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), pt15, False)
            result16 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), pt16, False)
            result4 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), pt4, False)
            result6 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), pt6, False)


            # print(result1,result2,result13,result14,result15,result16,result4,result6)


            # startPoint2[0] = int(startPoint1_X)
            # startPoint2[1] = int(startPoint1_Y+z)
            # cv2.circle(canvas, (startPoint2[0],startPoint2[1]), 8, (0, 0, 255), -1)  # 黒色の点



            cv2.circle(canvas, (int(startPoint1_X),int(startPoint1_Y)), 1, (0, 0, 0), -1)  # 黒色の点

            
            # 条件を満たしたら、correct_listに保存
            if result1==1 and result2==1 and result13==1 and result14==1 and result15==1 and result16==1 and result6==1 and result4==-1:
                # print(result1,result2,result13,result14,result15,result16,result6,result4)
                correct_list.append([startPoint1_X,startPoint1_Y])

            startPoint1_Y += yoko_distance
            
        #  包装紙の半分以上探索しており、result6の点が包装紙外ならば、探索を終了する。
        if naname_roop_count > paperY/2 and result6 == -1:
            break
        
        startPoint1_Y -= x+yoko_distance
        # 描画が完了したら、斜め上に移動
        # 斜めへの移動の際、dx,dyの加算だけでは毎回生じる誤差が蓄積して全体の探索位置がずれてしまうため、
        # 描画の初期位置(startPoint1_X_initial,startPoint1_Y_initial)を基準として描画位置を決めている。
        startPoint1_X = startPoint1_X_initial + dy *(naname_roop_count)
        startPoint1_Y = startPoint1_Y_initial + dx *(naname_roop_count)
        
    print(str(while_count)+"回目の探索終了")  
    # print(correct_list)


    ############correct_listに入っている座標の中から、一番中央値に近い座標を抽出するコード###################

    if correct_list:
        # correct_list内の点を確認するためのコード　赤色で再描画している。　※最終的にはいらない
        for point in correct_list:
            point[0] = int(point[0])
            point[1] = int(point[1])    
            # pointは[x, y]形式なので、tuple()でタプルに変換して渡す
            cv2.circle(canvas, tuple(point), 2, (0, 0, 255), -1)  # 赤色の点　　　　　　　　　　条件を満たす開始位置を赤色で表示

        
        
        x_coords = [p[0] for p in correct_list]
        y_coords = [p[1] for p in correct_list]

        correct_x_median = np.median(x_coords)
        correct_y_median = np.median(y_coords)

        # 中央値からの距離が一番小さいcorrect_listの座標を取得する
        correct_closest_point = min(correct_list, key=lambda p: (abs(p[0] - correct_x_median) + abs(p[1] - correct_y_median)))
        print(tuple(correct_closest_point))
        cv2.circle(canvas, tuple(correct_closest_point), 4, (255, 0, 255), -1)  # 黒色の点
        
        
        # 周囲のポイントをカウント
        surrounding_points = [
            point for point in correct_list 
            if abs(point[0] - correct_closest_point[0]) <= threshold_distance and 
            abs(point[1] - correct_closest_point[1]) <= threshold_distance
        ]

        # for point in surrounding_points:
        #     cv2.circle(canvas, tuple(point), 2, (42, 42, 165), -1)  # 茶色 (BGR)の円を描画　　　　　　★最適位置につけている余白部分

        # 周囲 4～6px の範囲にあるポイントをカウント
        ring_points = [
            point for point in correct_list
            if min_threshold_distance <= math.sqrt((point[0] - correct_closest_point[0])**2 + (point[1] - correct_closest_point[1])**2) <= max_threshold_distance
        ]
        print(f"周囲のポイント数: {len(ring_points)}")


        # 周囲に30個以上のポイントが無ければ警告を表示
        if len(ring_points)!=0:
            print("包装紙は適しています")
                ######展開図の各座標

            # startPoint2=[correct_closest_point[0]-z,correct_closest_point[1]]
            # startPoint3=[correct_closest_point[0]-z,correct_closest_point[1]+x]
            startPoint4=[correct_closest_point[0],correct_closest_point[1]+x]
            # startPoint5=[correct_closest_point[0]+y,correct_closest_point[1]+x]
            startPoint6=[correct_closest_point[0]+y,correct_closest_point[1]]
            # startPoint7=[correct_closest_point[0]+y+z,correct_closest_point[1]+x]
            # startPoint8=[correct_closest_point[0]+y+z,correct_closest_point[1]]
            # startPoint9=[correct_closest_point[0]+y+z,correct_closest_point[1]-z]
            # startPoint10=[correct_closest_point[0]+y+z+y,correct_closest_point[1]-z]
            # startPoint11=[correct_closest_point[0]+y+z+y,correct_closest_point[1]]
            # startPoint12=[correct_closest_point[0]+y+z+y,correct_closest_point[1]+x]
            # startPoint13=[correct_closest_point[0]+y+z+y,correct_closest_point[1]+x+z]
            # startPoint14=[correct_closest_point[0]+y+z,correct_closest_point[1]+x+z]
            # startPoint15=[correct_closest_point[0]+y+z+y+z,correct_closest_point[1]]
            # startPoint16=[correct_closest_point[0]+y+z+y+z,correct_closest_point[1]+x]


            #################################商品の展開図の作成#########################################################
            # surface1 = np.array([correct_closest_point,startPoint2,startPoint3,startPoint4])
            # surface2 = np.array([correct_closest_point,startPoint4,startPoint5,startPoint6])
            # surface3 = np.array([startPoint6,startPoint5,startPoint7,startPoint8])
            # surface4 = np.array([startPoint8,startPoint7,startPoint12,startPoint11])
            # surface5 = np.array([startPoint11,startPoint12,startPoint16,startPoint15])
            # surface6 = np.array([startPoint8,startPoint9,startPoint10,startPoint11])
            # surface7 = np.array([startPoint7,startPoint14,startPoint13,startPoint12])

            # surface1 = np.round(surface1).astype(int)
            # surface2 = np.round(surface2).astype(int)
            # surface3 = np.round(surface3).astype(int)
            # surface4 = np.round(surface4).astype(int)
            # surface5 = np.round(surface5).astype(int)
            # surface6 = np.round(surface6).astype(int)
            # surface7 = np.round(surface7).astype(int)
            
            # # 面を描画
            # cv2.polylines(canvas, [surface1], isClosed=True, color=(0, 255, 0), thickness=2)
            # cv2.polylines(canvas, [surface2], isClosed=True, color=(0, 255, 0), thickness=2)
            # cv2.polylines(canvas, [surface3], isClosed=True, color=(0, 255, 0), thickness=2)
            # cv2.polylines(canvas, [surface4], isClosed=True, color=(0, 255, 0), thickness=2)
            # cv2.polylines(canvas, [surface5], isClosed=True, color=(0, 255, 0), thickness=2)
            # cv2.polylines(canvas, [surface6], isClosed=True, color=(0, 255, 0), thickness=2)
            # cv2.polylines(canvas, [surface7], isClosed=True, color=(0, 255, 0), thickness=2)
            
            clear_checker = 1

        else:
            print("包装紙は適している範囲が狭すぎます")
    else:
        print("包装紙に、置ける場所がありません")


    
    if clear_checker == 1 or while_count > 2:
        break

result_text_position = (1150, 230)  # 長方形の右横にテキストを配置
if clear_checker:
    
    # テキストを表示
    cv2.putText(canvas, "Paper_size:"+ str(while_count), result_text_position, cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3, cv2.LINE_AA)

    print("使用した包装紙は"+ str(paperX),str(paperY)+"です")
    print("使用した包装紙は"+ str(while_count)+"枚目の包装紙です")

# 青で長方形を塗りつぶし
# cv2.rectangle(canvas, tuple(startPoint4), tuple(startPoint6), (255, 0, 0), -1)  # -1は塗りつぶし

    # cv2.rectangle(canvas, tuple(map(int, startPoint4)), tuple(map(int, startPoint6)), (255, 0, 0), -1)
else:
    cv2.putText(canvas, "no place", result_text_position, cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3, cv2.LINE_AA)

# ウィンドウに表示
cv2.imshow('Projector Window', canvas)  # ウィンドウに描画した画像を表示


# キー入力待ち（例えば、'q'キーで終了）
while True:
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()

# 必要なデータの処理が終わったら、明示的に削除
del rotated_PaperPoints_list
del canvas
del correct_list

# 可能ならばガベージコレクタを強制的に呼び出す
import gc
gc.collect()
















######展開図の各座標
# startPoint2=[startPoint1_X,startPoint1_Y+z]
# startPoint3=[startPoint1_X+x,startPoint1_Y+z]
# startPoint4=[startPoint1_X+x,startPoint1_Y]
# startPoint5=[startPoint1_X+x,startPoint1_Y-y]
# startPoint6=[startPoint1_X,startPoint1_Y-y]
# startPoint7=[startPoint1_X+x,startPoint1_Y-y-z]
# startPoint8=[startPoint1_X,startPoint1_Y-y-z]
# startPoint9=[startPoint1_X-z,startPoint1_Y-y-z]
# startPoint10=[startPoint1_X-z,startPoint1_Y-y-z-y]
# startPoint11=[startPoint1_X,startPoint1_Y-y-z-y]
# startPoint12=[startPoint1_X+x,startPoint1_Y-y-z-y]
# startPoint13=[startPoint1_X+x+z,startPoint1_Y-y-z-y]
# startPoint14=[startPoint1_X+x+z,startPoint1_Y-y-z]
# startPoint15=[startPoint1_X,startPoint1_Y-y-z-y-z]
# startPoint16=[startPoint1_X+x,startPoint1_Y-y-z-y-z]

#######横の探索############
# 判定に必要な点だけ判定
# result1 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), (startPoint1_X,startPoint1_Y), False)
# result2 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint2), False)
# result13 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint13), False)
# result14 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint14), False)
# result15 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint15), False)
# result16 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint16), False)
# result4 = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), tuple(startPoint4), False)
# # 条件を満たしたら、correct_listに保存
# if result1 and result2 and result13 and result14 and result15 and result16 and not result4:
#     correct_list.append([startPoint1_X,startPoint1_Y])
    

# while yoko_roop_count<17:

# cv2.circle(canvas, (startPoint1_X, startPoint1_Y), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint2), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint3), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint4), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint5), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint6), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint7), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint8), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint9), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint10), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint11), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint12), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint13), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint14), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint15), 8, (0, 0, 0), -1)  # 黒色の点
# cv2.circle(canvas, tuple(startPoint16), 8, (0, 0, 0), -1)  # 黒色の点

    # startPoint1_X+= (x/5)
    #展開図の角が包装紙の中にあるか確認
    







# # correct_closest_point周辺の座標数をカウントするために範囲を指定
# threshold_distance = 5  # 範囲を30ピクセルに設定

# # 周囲のポイントをカウント
# surrounding_points = [
#     point for point in correct_list 
#     if abs(point[0] - correct_closest_point[0]) <= threshold_distance and 
#        abs(point[1] - correct_closest_point[1]) <= threshold_distance
# ]

# for point in surrounding_points:
#     cv2.circle(canvas, tuple(point), 2, (42, 42, 165), -1)  # 茶色 (BGR)の円を描画


# # 周囲に30個以上のポイントが無ければ警告を表示
# if len(surrounding_points) < threshold_distance:
#     print("この包装紙は適していません")
# else:
#     print("包装紙は適しています")


# while roop_count < 26:
    
#     result = cv2.pointPolygonTest(np.array(rotated_PaperPoints_list, dtype=np.int32), (startPoint1_X,startPoint1_Y), False)

#     # 内部になかったら、斜めに動かす
#     if result!=1:
#         # x と y にそれぞれ移動量を足して新しい座標を計算
#         startPoint1_X = startPoint1_X + dx
#         startPoint1_Y = startPoint1_Y - dy  # 画面の座標系では y は下方向が正なので、上に動かすためにマイナスする

    
    
#     # x と y にそれぞれ移動量を足して新しい座標を計算
#     startPoint1_X = startPoint1_X + dx
#     startPoint1_Y = startPoint1_Y - dy  # 画面の座標系では y は下方向が正なので、上に動かすためにマイナスする

#     startPoint1_X = startPoint1_X.astype(int)
#     startPoint1_Y = startPoint1_Y.astype(int)

#     cv2.circle(canvas, (startPoint1_X, startPoint1_Y), 8, (0, 0, 0), -1)  # 黒色の点
#     roop_count +=1
    
    






