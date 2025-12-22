import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List
from sqlalchemy import text
from sqlmodel import create_engine
from app.core.config import settings



# Utilities for SQL literal construction 
def sql_str(s: str) -> str:
    """Return SQL single-quoted string literal with escaping."""
    s = str(s).replace("'", "''")  
    return f"'{s}'"

def uuid_lit(u: uuid.UUID) -> str:
    """Return CAST('<uuid>' AS UUID) literal."""
    return f"CAST({sql_str(str(u))} AS UUID)"

def bool_lit(b: bool) -> str:
    return "true" if b else "false"

def ts_lit(dt: datetime) -> str:
    """Return TIMESTAMP 'YYYY-MM-DD HH:MM:SS' literal (no timezone)."""
    return f"TIMESTAMP '{dt.strftime('%Y-%m-%d %H:%M:%S')}'"

def map_vv_lit(d: Dict[str, str]) -> str:
    """
    Return CAST(JSON '<json>' AS MAP(VARCHAR, VARCHAR)).
    Ensures values are strings.
    """
    as_str = {str(k): str(v) for k, v in d.items()}
    return f"CAST(JSON {sql_str(json.dumps(as_str))} AS MAP(VARCHAR, VARCHAR))"

def array_varchar_lit(items: List[str]) -> str:
    return "ARRAY[" + ", ".join(sql_str(x) for x in items) + "]"

def array_map_vv_lit(list_of_dicts: List[Dict[str, str]]) -> str:
    inner = ", ".join(map_vv_lit(d) for d in list_of_dicts)
    return f"ARRAY[{inner}]"



# Populate database with dummy data for testing
def create_dummy_data(engine):
    # Generate IDs
    # Users
    user1 = uuid.uuid4()
    user2 = uuid.uuid4()

    # # Season
    # season1 = uuid.uuid4()

    # # Rallies (2)
    # rally1 = uuid.uuid4()
    # rally2 = uuid.uuid4()

    # # Stages (2 per rally)
    # stage_r1_s1 = uuid.uuid4()
    # stage_r1_s2 = uuid.uuid4()
    # stage_r2_s1 = uuid.uuid4()
    # stage_r2_s2 = uuid.uuid4()

    # # Drivers (2) and Cars (2)
    # driver1 = uuid.uuid4()
    # driver2 = uuid.uuid4()
    # car1 = uuid.uuid4()
    # car2 = uuid.uuid4()

    # # Rally-specific driving per (rally, driver)
    # rsd_r1_d1 = uuid.uuid4()
    # rsd_r1_d2 = uuid.uuid4()
    # rsd_r2_d1 = uuid.uuid4()
    # rsd_r2_d2 = uuid.uuid4()


    now = datetime.now()
    later = now + timedelta(days=30)  # 30 days from now
    later = later.replace(hour=23, minute=59, second=59, microsecond=0)

    # # Stage-specific driving and telemetry per (stage, driver) -> 8 each
    # ssd = {}       # (stage, driver) -> ssd_id
    # tel = {}       # (stage, driver) -> telemetry_id
    # for stg in [stage_r1_s1, stage_r1_s2, stage_r2_s1, stage_r2_s2]:
    #     for drv in [driver1, driver2]:
    #         ssd[(stg, drv)] = uuid.uuid4()
    #         tel[(stg, drv)] = uuid.uuid4()

    # # meta_stage_driver rows (8)
    # msd_rows = [uuid.uuid4() for _ in range(8)]

    # News (2)
    news1 = uuid.uuid4()
    news2 = uuid.uuid4()
    news3 = uuid.uuid4()
    news4 = uuid.uuid4()
    news5 = uuid.uuid4()

    # News Summary (1)
    news_summary = uuid.uuid4()

    # Polls (2) and options (3–4 each) and votes
    poll1 = uuid.uuid4()
    poll2 = uuid.uuid4()

    p1_o1 = uuid.uuid4()
    p1_o2 = uuid.uuid4()
    p1_o3 = uuid.uuid4()

    p2_o1 = uuid.uuid4()
    p2_o2 = uuid.uuid4()
    p2_o3 = uuid.uuid4()
    p2_o4 = uuid.uuid4()

    # Votes
    v1 = uuid.uuid4()
    v2 = uuid.uuid4()
    v3 = uuid.uuid4()
    v4 = uuid.uuid4()

    # Build INSERT statements (multi-row where possible)
    with engine.begin() as conn:

        # USERS (2)
        users_vals = ",\n".join([
            f"({uuid_lit(user1)}, {sql_str('alice@example.com')}, {sql_str('qwerty@12345')}, {bool_lit(True)}, {bool_lit(False)}, {sql_str('Alice User')})",
            f"({uuid_lit(user2)}, {sql_str('bob@example.com')}, {sql_str('qwerty@12345')}, {bool_lit(True)}, {bool_lit(False)}, {sql_str('Bob User')})",
        ])
        conn.execute(text(f"""
            INSERT INTO users (id, email, hashed_password, is_active, is_superuser, full_name)
            VALUES
            {users_vals}
        """))
    #     print("Inserted sample data into USERS table!")

    #     # SEASON (1)
    #     conn.execute(text(f"""
    #         INSERT INTO season (id, year)
    #         VALUES ({uuid_lit(season1)}, {int(2025)})
    #     """))
    #     print("Inserted sample data into SEASON table!")

    #     # RALLIES (2)
    #     rally_vals = ",\n".join([
    #         f"({uuid_lit(rally1)}, {sql_str('Rally Finland 2025')}, {sql_str('completed')}, {map_vv_lit({'country':'Finland','surface':'gravel', 'total_distance': '260.286 km'})}, {ts_lit(now)}, {ts_lit(now)})",
    #         f"({uuid_lit(rally2)}, {sql_str('Rally Portugal 2025')}, {sql_str('active')}, {map_vv_lit({'country':'Portugal','surface':'mixed', 'total_distance': '306.198 km"'})}, {ts_lit(now)}, {ts_lit(now)})",
    #     ])
    #     conn.execute(text(f"""
    #         INSERT INTO rally (id, name, status, meta_data, created_at, updated_at)
    #         VALUES
    #         {rally_vals}
    #     """))
    #     print("Inserted sample data into RALLY table!")

    #     # STAGES (4, two per rally)
    #     stage_vals = ",\n".join([
    #         f"({uuid_lit(stage_r1_s1)}, {sql_str('SS1 - Monaco')}, "
    #         f"{map_vv_lit({'length_km':'3.5', 'stage_number': '1'})}, "
    #         f"{map_vv_lit({'gps_path':'polylineA'})}, "
    #         f"{map_vv_lit({'class_A':'ROI1'})}, {ts_lit(now)}, {ts_lit(now)})",

    #         f"({uuid_lit(stage_r1_s2)}, {sql_str('SS2 - Monaco')}, "
    #         f"{map_vv_lit({'length_km':'6.2', 'stage_number': '2'})}, "
    #         f"{map_vv_lit({'gps_path':'polylineB'})}, "
    #         f"{map_vv_lit({'class_B':'ROI2'})}, {ts_lit(now)}, {ts_lit(now)})",

    #         f"({uuid_lit(stage_r2_s1)}, {sql_str('SS1 - Silverstone')}, "
    #         f"{map_vv_lit({'length_km':'11.0', 'stage_number': '1'})}, "
    #         f"{map_vv_lit({'gps_path':'polylineC'})}, "
    #         f"{map_vv_lit({'class_A':'ROI3'})}, {ts_lit(now)}, {ts_lit(now)})",

    #         f"({uuid_lit(stage_r2_s2)}, {sql_str('SS2 - Silverstone')}, "
    #         f"{map_vv_lit({'length_km':'12.3', 'stage_number': '2'})}, "
    #         f"{map_vv_lit({'gps_path':'polylineD'})}, "
    #         f"{map_vv_lit({'class_C':'ROI4'})}, {ts_lit(now)}, {ts_lit(now)})",
    #     ])
    #     conn.execute(text(f"""
    #         INSERT INTO stage (id, name, meta_data, track_data, roi_segmentation, created_at, updated_at)
    #         VALUES
    #         {stage_vals}
    #     """))
    #     print("Inserted sample data into STAGE table!")

    #     # DRIVERS (2)
    #     driver_vals = ",\n".join([
    #         f"({uuid_lit(driver1)}, {sql_str('Kalle Rovanperä')}, "
    #         f"{sql_str('https://toyotagazooracing.com/-/media/TMC/tgr/global/contents/wrc/images/teamanddriver/2022/elfyn_evans_220117.jpg')}, "
    #         f"{map_vv_lit({'aggressiveness':'0.7','precision':'0.3', 'consistency':'0.7','adaptability':'0.3', 'smoothness':'0.7','braking_efficiency':'0.3'})}, "
    #         f"{map_vv_lit({'team':'Toyota'})}, {ts_lit(now)}, {ts_lit(now)})",

    #         f"({uuid_lit(driver2)}, {sql_str('Thierry Neuville')}, "
    #         f"{sql_str('https://toyotagazooracing.com/-/media/TMC/tgr/global/contents/wrc/images/teamanddriver/2022/elfyn_evans_220117.jpg')}, "
    #         f"{map_vv_lit({'aggressiveness':'0.4','precision':'0.8', 'consistency':'0.6','adaptability':'0.4', 'smoothness':'0.9','braking_efficiency':'0.9'})}, "
    #         f"{map_vv_lit({'team':'Hyundai'})}, {ts_lit(now)}, {ts_lit(now)})",
    #     ])
    #     conn.execute(text(f"""
    #         INSERT INTO driver (id, full_name, image_url, overall_driving_styles, meta_data, created_at, updated_at)
    #         VALUES
    #         {driver_vals}
    #     """))
    #     print("Inserted sample data into DRIVER table!")

    #     # CARS (2)
    #     car_vals = ",\n".join([
    #         f"({uuid_lit(car1)}, 'CAR A', {map_vv_lit({'make':'Toyota','model':'GR Yaris Rally1'})}, {ts_lit(now)}, {ts_lit(now)})",
    #         f"({uuid_lit(car2)}, 'CAR B', {map_vv_lit({'make':'Hyundai','model':'i20 N Rally1'})}, {ts_lit(now)}, {ts_lit(now)})",
    #     ])
    #     conn.execute(text(f"""
    #         INSERT INTO car (id, name, meta_data, created_at, updated_at)
    #         VALUES
    #         {car_vals}
    #     """))
    #     print("Inserted sample data into CAR table!")

    #     # RALLY-SPECIFIC DRIVING (4 = 2 rallies × 2 drivers)
    #     rsd_vals = ",\n".join([
    #         f"({uuid_lit(rsd_r1_d1)}, {map_vv_lit({'aggressiveness':'0.7','precision':'0.3', 'consistency':'0.9','adaptability':'0.3', 'smoothness':'0.9', 'pace':'fast','consistency':'high'})}, {ts_lit(now)}, {ts_lit(now)})",
    #         f"({uuid_lit(rsd_r1_d2)}, {map_vv_lit({'aggressiveness':'0.4','precision':'0.4', 'consistency':'0.2','adaptability':'0.3', 'smoothness':'0.1', 'pace':'fast','consistency':'medium'})}, {ts_lit(now)}, {ts_lit(now)})",
    #         f"({uuid_lit(rsd_r2_d1)}, {map_vv_lit({'aggressiveness':'0.1','precision':'0.8', 'consistency':'0.4','adaptability':'0.3', 'smoothness':'0.4', 'pace':'very_fast','consistency':'medium'})}, {ts_lit(now)}, {ts_lit(now)})",
    #         f"({uuid_lit(rsd_r2_d2)}, {map_vv_lit({'aggressiveness':'0.2','precision':'0.2', 'consistency':'0.8','adaptability':'0.3', 'smoothness':'0.8', 'pace':'fast','consistency':'high'})}, {ts_lit(now)}, {ts_lit(now)})",
    #     ])
    #     conn.execute(text(f"""
    #         INSERT INTO rally_specific_driving (id, rally_specific_driving_styles_json, created_at, updated_at)
    #         VALUES
    #         {rsd_vals}
    #     """))
    #     print("Inserted sample data into RALLY_SPECIFIC_DRIVING table!")

    #     # STAGE-SPECIFIC DRIVING (8)
    #     ssd_rows_sql = []
    #     for stg in [stage_r1_s1, stage_r1_s2, stage_r2_s1, stage_r2_s2]:
    #         for drv in [driver1, driver2]:
    #             ssd_id = ssd[(stg, drv)]
    #             ssd_rows_sql.append(
    #                 f"({uuid_lit(ssd_id)}, "
    #                 f"{map_vv_lit({'aggressiveness':'0.4','precision':'0.8', 'consistency':'0.6','adaptability':'0.4', 'smoothness':'0.9','braking_efficiency':'0.9', 'average_speed_kmh': '180', 'max_speed_kmh': '300', 'max_throttle_position': '100', 'average_throttle_position': '80'})}, "
    #                 f"{map_vv_lit({'ROI_class_A':'0.75','ROI_class_B':'0.60'})}, "
    #                 f"{ts_lit(now)}, {ts_lit(now)})"
    #             )
    #     conn.execute(text(f"""
    #         INSERT INTO stage_specific_driving (id, stagespecific_driving_styles_json, roi_class_specific_driving_styles_json, created_at, updated_at)
    #         VALUES
    #         {", ".join(ssd_rows_sql)}
    #     """))
    #     print("Inserted sample data into STAGE_SPECIFIC_DRIVING table!")

    #     # TELEMETRY (8), one per (stage, driver)
    #     tel_rows_sql = []
    #     for stg in [stage_r1_s1, stage_r1_s2, stage_r2_s1, stage_r2_s2]:
    #         for drv in [driver1, driver2]:
    #             tel_id = tel[(stg, drv)]
    #             tel_rows_sql.append(
    #                 f"({uuid_lit(tel_id)}, "
    #                 f"{array_map_vv_lit([{'stage_id': str(stg), 'driver_id': str(drv), 'speed_avg_kmh': '120.5', 'max_lat_g': '1.3'}])}, "
    #                 f"{array_map_vv_lit([{'stage_id': str(stg), 'driver_id': str(drv), 'speed_avg_kmh': '120.5', 'max_lat_g': '1.3'}])}, "
    #                 f"{map_vv_lit({'source':'onboard','unit':'metric'})}, "
    #                 f"{ts_lit(now)}, {ts_lit(now)})"
    #             )
    #     conn.execute(text(f"""
    #         INSERT INTO telemetry (id, stagedriver_data, stagedriver_data_t_interval, meta_data, created_at, updated_at)
    #         VALUES
    #         {", ".join(tel_rows_sql)}
    #     """))
    #     print("Inserted sample data into TELEMETRY table!")

    #     # META_STAGE_DRIVER (8) wiring everything together
    #     # Mapping (rally, stage) to rally-specific driving per driver
    #     rsd_map = {
    #         (rally1, driver1): rsd_r1_d1,
    #         (rally1, driver2): rsd_r1_d2,
    #         (rally2, driver1): rsd_r2_d1,
    #         (rally2, driver2): rsd_r2_d2,
    #     }
    #     stages_by_rally = {
    #         rally1: [stage_r1_s1, stage_r1_s2],
    #         rally2: [stage_r2_s1, stage_r2_s2],
    #     }
    #     msd_rows_sql = []
    #     msd_idx = 0
    #     for rly, stages in stages_by_rally.items():
    #         for stg in stages:
    #             for drv, car in [(driver1, car1), (driver2, car2)]:
    #                 msd_id = msd_rows[msd_idx]; msd_idx += 1
    #                 msd_rows_sql.append(
    #                     f"({uuid_lit(msd_id)}, "
    #                     f"{uuid_lit(season1)}, {uuid_lit(rly)}, {uuid_lit(drv)}, {uuid_lit(car)}, "
    #                     f"{uuid_lit(tel[(stg, drv)])}, {uuid_lit(stg)}, "
    #                     f"{uuid_lit(ssd[(stg, drv)])}, {uuid_lit(rsd_map[(rly, drv)])})"
    #                 )
    #     conn.execute(text(f"""
    #         INSERT INTO meta_stage_driver (id, season_id, rally_id, driver_id, car_id, telemetry_id, stage_id, stage_specific_driving_id, rally_specific_driving_id)
    #         VALUES
    #         {", ".join(msd_rows_sql)}
    #     """))
    #     print("Inserted sample data into META_STAGE_DRIVER table!")

        # NEWS (2)
        news_vals = ",\n".join([
            f"({uuid_lit(news1)}, {sql_str('Hyundai steps up preparations for Central European Rally')}, "
            f"{sql_str('Hyundai Motorsport will field entries in two national rallies to prepare for the FIA World Rally Championship’s return to asphalt at the Central European Rally next month.')}, "
            f"{sql_str('')}, "
            f"{sql_str('https://news-bucket-1pbxxx8559fggel.s3.eu-de.cloud-object-storage.appdomain.cloud/hyundai_central_europe.jpeg')}, "
            f"{sql_str('https://www.wrc.com/en/news/hyundai-steps-up-preparations-for-central-european-rally')}, "
            f"{array_varchar_lit(['hyundai', 'wrc', 'central-european-rally'])}, "
            f"{map_vv_lit({'author':'Editorial','lang':'en'})}, "
            f"{ts_lit(now)}, {ts_lit(now)}, {ts_lit(now)})",

            f"({uuid_lit(news2)}, {sql_str('How Adamo’s will to win lured Tänak to Hyundai')}, "
            f"{sql_str('This has always been the mantra of former Hyundai Motorsport team principal Andrea Adamo throughout his motorsport career. From an early age, Adamo knew his destiny was to work in motorsport, boldly telling his parents at the age of 15 that he would become a race car engineer, and in his words it was not a dream but a target – one which was achieved though hard graft and determination. Adamo is one of motorsport’s most driven individuals. If there is a target, then most likely it will be analysed to the nth degree before it is achieved.')}, "
            f"{sql_str('')}, "
            f"{sql_str('https://news-bucket-1pbxxx8559fggel.s3.eu-de.cloud-object-storage.appdomain.cloud/hyundai_adamo.jpeg')}, "
            f"{sql_str('https://www.wrc.com/en/news/how-adamos-will-to-win-lured-tanak-to-hyundai')}, "
            f"{array_varchar_lit(['adamo', 'tänak', 'hyundai-history'])}, "
            f"{map_vv_lit({'author':'Editorial','lang':'en'})}, "
            f"{ts_lit(now)}, {ts_lit(now)}, {ts_lit(now)})",

            f"({uuid_lit(news3)}, {sql_str('Fourmaux takes on Formula E Machinery in Hankook film crossover')}, "
            f"{sql_str('Hyundai Motorsport’s Adrien Fourmaux recently swapped his Hyundai i20 N Rally1 for a single-seater electric racer as part of a Hankook-led crossover activation at the 2025 London E-Prix.')}, "
            f"{sql_str('')}, "
            f"{sql_str('https://news-bucket-1pbxxx8559fggel.s3.eu-de.cloud-object-storage.appdomain.cloud/fourmax.jpeg')}, "
            f"{sql_str('https://www.wrc.com/en/news/fourmaux-takes-on-formula-e-machinery-in-hankook-film-crossover')}, "
            f"{array_varchar_lit(['fourmaux', 'formula-e', 'hankook'])}, "
            f"{map_vv_lit({'author':'Editorial','lang':'en'})}, "
            f"{ts_lit(now)}, {ts_lit(now)}, {ts_lit(now)})",

            f"({uuid_lit(news4)}, {sql_str('Simulator work offers hope for McErlean after Chile struggles')}, "
            f"{sql_str('Josh McErlean is hoping recent simulator work with Ford Performance will pay dividends as he looks to bounce back from a difficult Rally Chile Bio Bío and reset for the WRC’s return to asphalt.')}, "
            f"{sql_str('')}, "
            f"{sql_str('https://news-bucket-1pbxxx8559fggel.s3.eu-de.cloud-object-storage.appdomain.cloud/mclearen_simulator.jpeg')}, "
            f"{sql_str('https://www.wrc.com/en/news/simulator-work-offers-hope-for-mcerlean-after-chile-struggles')}, "
            f"{array_varchar_lit(['mcerlean', 'ford', 'simulator'])}, "
            f"{map_vv_lit({'author':'Editorial','lang':'en'})}, "
            f"{ts_lit(now)}, {ts_lit(now)}, {ts_lit(now)})",

            f"({uuid_lit(news5)}, {sql_str('Hyundai cuts Tänak loose for final three rallies')}, "
            f"{sql_str('Hyundai has confirmed that Ott Tänak will not score manufacturer points on the final three rounds of the 2025 season - a move designed to give the Estonian maximum flexibility in his slim title bid.')}, "
            f"{sql_str('')}, "
            f"{sql_str('https://news-bucket-1pbxxx8559fggel.s3.eu-de.cloud-object-storage.appdomain.cloud/ott-tanak.jpeg')}, "
            f"{sql_str('https://www.wrc.com/en/news/hyundai-cuts-t%C3%A4nak-loose-for-final-three-rallies')}, "
            f"{array_varchar_lit(['hyundai', 'tänak', 'wrc'])}, "
            f"{map_vv_lit({'author':'Editorial','lang':'en'})}, "
            f"{ts_lit(now)}, {ts_lit(now)}, {ts_lit(now)})",
        ])
        conn.execute(text(f"""
            INSERT INTO news (id, title, content, genai_summary, image_url, raw_url, tags, meta_data, published_date, created_at, updated_at)
            VALUES
            {news_vals}
        """))
        print("Inserted sample data into NEWS table!")

        # # NEWS SUMMARY (1)
        # news_summary_vals = ",\n".join([
        #     f"({uuid_lit(news_summary)}, {sql_str('Hyundai readies for the Central European Rally with Neuville and Fourmaux gaining asphalt mileage, while Tänak is freed from manufacturer points to boost his title bid. McErlean turns to simulator work after Chile struggles, and Hyundai’s winning mindset plus Fourmaux’s Formula E crossover showcase its broader push.')}, "
        #     f"{array_varchar_lit([])}, "
        #     f"{map_vv_lit({'author':'Editorial','lang':'en'})}, "
        #     f"{ts_lit(now)}, {ts_lit(now)}, {ts_lit(now)})",
        # ])
        # conn.execute(text(f"""
        #     INSERT INTO news_summary (id, genai_summary, tags, meta_data, published_date, created_at, updated_at)
        #     VALUES
        #     {news_summary_vals}
        # """))
        # print("Inserted sample data into NEWS SUMMARY table!")

        news_summary_id = uuid.uuid4()
        now = datetime.now()

        news_text = (
            "Hyundai readies for the Central European Rally with Neuville and Fourmaux gaining asphalt mileage, "
            "while Tänak is freed from manufacturer points to boost his title bid. "
            "McErlean turns to simulator work after Chile struggles, and Hyundai’s winning mindset plus "
            "Fourmaux’s Formula E crossover showcase its broader push."
        )

        # Prepare values safely
        news_summary_vals = f"""(
            {uuid_lit(news_summary_id)},
            {sql_str(news_text)},
            {array_varchar_lit([])},
            {map_vv_lit({'author': 'Editorial', 'lang': 'en'})},
            {ts_lit(now)},
            {ts_lit(now)},
            {ts_lit(now)}
        )"""

        # Execute insert
        conn.execute(text(f"""
            INSERT INTO news_summary (id, genai_summary, tags, meta_data, published_date, created_at, updated_at)
            VALUES {news_summary_vals}
        """))
        print("Inserted sample data into NEWS SUMMARY table!")

        # POLLS (2)
        poll_vals = ",\n".join([
            f"({uuid_lit(poll1)}, {sql_str('Who wins Rally Finland 2025?')}, {ts_lit(now)}, {ts_lit(now)}, {ts_lit(later)})",
            f"({uuid_lit(poll2)}, {sql_str('Best stage of Rally Portugal?')}, {ts_lit(now)}, {ts_lit(now)}, {ts_lit(later)})",
        ])
        conn.execute(text(f"""
            INSERT INTO poll (id, question, created_at, updated_at, expires_at)
            VALUES 
            {poll_vals}
        """))
        print("Inserted sample data into POLL table!")

        # POLL OPTIONS
        p1_opts_vals = ",\n".join([
            f"({uuid_lit(p1_o1)}, {sql_str('Rovanperä')}, {uuid_lit(poll1)})",
            f"({uuid_lit(p1_o2)}, {sql_str('Neuville')}, {uuid_lit(poll1)})",
            f"({uuid_lit(p1_o3)}, {sql_str('Evans')}, {uuid_lit(poll1)})",
        ])
        conn.execute(text(f"""
            INSERT INTO poll_option (id, text, poll_id)
            VALUES
            {p1_opts_vals}
        """))

        p2_opts_vals = ",\n".join([
            f"({uuid_lit(p2_o1)}, {sql_str('Fafe SS1')}, {uuid_lit(poll2)})",
            f"({uuid_lit(p2_o2)}, {sql_str('Fafe SS2')}, {uuid_lit(poll2)})",
            f"({uuid_lit(p2_o3)}, {sql_str('Lousã')}, {uuid_lit(poll2)})",
            f"({uuid_lit(p2_o4)}, {sql_str('Mortágua')}, {uuid_lit(poll2)})",
        ])
        conn.execute(text(f"""
            INSERT INTO poll_option (id, text, poll_id)
            VALUES
            {p2_opts_vals}
        """))
        print("Inserted sample data into POLL_OPTION table!")

        # POLL VOTES (>=2 users voting)
        votes_vals = ",\n".join([
            f"({uuid_lit(v1)}, {uuid_lit(user1)}, {uuid_lit(p1_o1)}, {ts_lit(now)})",    # Alice -> p1 Rovanperä
            f"({uuid_lit(v2)}, {uuid_lit(user2)}, {uuid_lit(p1_o2)}, {ts_lit(now)})",    # Bob -> p1 Neuville
            f"({uuid_lit(v3)}, {uuid_lit(user1)}, {uuid_lit(p2_o1)}, {ts_lit(now)})",    # Alice -> p2 Fafe SS1
            f"({uuid_lit(v4)}, {uuid_lit(user2)}, {uuid_lit(p2_o2)}, {ts_lit(now)})",    # Bob -> p2 Fafe SS2
        ])
        conn.execute(text(f"""
            INSERT INTO poll_vote (id, user_id, option_id, created_at)
            VALUES
            {votes_vals}
        """))
        print("Inserted sample data into POLL_VOTE table!")

    print("\n[DONE]: Insertion of dummy data complete!!\n")



# Quick count check (per table)
def verify_counts(engine):
    tables = [
        "users", "season", "rally", "stage", "driver", "car",
        "stage_specific_driving", "rally_specific_driving",
        "telemetry", "meta_stage_driver", "news", "news_summary",
        "poll", "poll_option", "poll_vote"
    ]
    with engine.connect() as conn:
        for t in tables:
            cnt = conn.execute(text(f"SELECT count(*) FROM {t}")).scalar()
            print(f"{t:28s} {cnt}")



if __name__ == "__main__":

    connect_args={
        'protocol': 'https',
    }
    engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI), connect_args=connect_args)

    create_dummy_data(engine)         
    verify_counts(engine) 