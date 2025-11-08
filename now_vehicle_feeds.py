from google.transit import gtfs_realtime_pb2
import requests
import datetime

TRIP_UPDATE_URL = "https://api-challenge.odpt.org/api/v4/gtfs/realtime/jreast_odpt_train_trip_update?acl:consumerKey="
VEHICLE_URL = "https://api-challenge.odpt.org/api/v4/gtfs/realtime/jreast_odpt_train_vehicle?acl:consumerKey="
ALERT_URL = "https://api-challenge.odpt.org/api/v4/gtfs/realtime/jreis_odpt_train_alert?acl:consumerKey="


def parse_feed(url):
    r = requests.get(url)
    r.raise_for_status()
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(r.content)
    return feed


# TripUpdate を dict にする（trip_id -> TripUpdate）
trip_feed = parse_feed(TRIP_UPDATE_URL)
trip_map = {}
for ent in trip_feed.entity:
    if ent.HasField("trip_update"):
        tu = ent.trip_update
        tid = tu.trip.trip_id
        trip_map[tid] = tu

# 例: vehicles から trip_id を見て遅延を表示
veh_feed = parse_feed(VEHICLE_URL)
for ent in veh_feed.entity[:20]:
    if ent.HasField("vehicle"):
        v = ent.vehicle
        tid = v.trip.trip_id if v.trip and v.trip.trip_id else None
        ts = v.timestamp
        pos = (
            (v.position.latitude, v.position.longitude) if v.position else (None, None)
        )
        print(
            "entity:", ent.id, "pos:", pos, "time:", datetime.datetime.fromtimestamp(ts)
        )
        if tid and tid in trip_map:
            tu = trip_map[tid]
            # trip-level delay
            delay = getattr(tu, "delay", None)
            print("  trip.delay:", delay)
            # stop_time_update の例（最初の一件）
            if tu.stop_time_update:
                stu = tu.stop_time_update[0]
                if stu.HasField("arrival") and stu.arrival.HasField("delay"):
                    print("  stop.arrival.delay:", stu.arrival.delay)
                if stu.HasField("arrival") and stu.arrival.HasField("time"):
                    print("  stop.arrival.time:", stu.arrival.time)
