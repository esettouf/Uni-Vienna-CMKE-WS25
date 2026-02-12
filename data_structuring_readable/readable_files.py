import pandas as pd
import json
from pathlib import Path
from shapely import wkt

def extractCoords(shape):
    if isinstance(shape, str):
        if shape.startswith("POINT ("):
            try:
                coordStr = shape[7:-1] # delete "POINT ("
                lon, lat = coordStr.split()
                return float(lon), float(lat)
            except:
                pass
        elif shape.startswith("POINT("):
            try:
                coordStr = shape[6:-1] # delete "POINT("
                lon, lat = coordStr.split()
                return float(lon), float(lat)
            except:
                pass
    return None, None

dataDir = Path("/app/backend/data")
dataDir.mkdir(parents=True, exist_ok=True)


def createReadableFiles(type: str):
    """
    Docstring for createReadableFiles
    
    :param type: Description
    :type type: str
        "normal" - keep original format (csv--> csv, json-->json)
        "csv" - convert everything to csv
        "json" - convert everything to json
    """

    # 1 verkehrsmittelwahl2023.csv
    try:
        df = pd.read_csv("data/verkehrsmittelwahl2023.csv", sep=";", decimal=",")
        
        df["city"] = "Vienna"
        df["aggregation_level"] = "city_total"
        df["data_coverage"] = "All districts combined"
        
        translation = {
            "NUTS1": "nuts1",
            "NUTS2": "nuts2",
            "NUTS3": "nuts3",
            "DISTRICT_CODE": "district_code",
            "SUB_DISTRICT_CODE": "sub_district_code",
            "YEAR": "year",
            "REF_YEAR": "reference_year",
            "BICYCLE": "bicycle_percent",
            "BIKESHARING": "bikesharing_percent",
            "BY_FOOT": "by_foot_percent",
            "CAR": "car_percent",
            "CARSHARING": "carsharing_percent",
            "MOTORBIKE": "motorbike_percent",
            "PUBLIC_TRANSPORT": "public_transport_percent"
        }
        
        df.rename(columns=translation, inplace=True)
        dropCol = ["district_code", "sub_district_code"]
        df = df.drop(columns=[col for col in dropCol if col in df.columns])
        
        desc = """# Vienna Transportation Mode Choice 2023 in the whole city of Vienna. This dataset shows percentage distribution of transportation modes in Vienna from 2005-2023. nuts2: viennas state."""


        if type == "csv" or type == "normal":           
            (dataDir / "transportation_mode_choice.csv").touch()
            df.to_csv(dataDir /"transportation_mode_choice.csv", index=False, mode="a", encoding="utf-8")
        if type=="json":
            #json implementations
            yearsData = []

            for _, row in df.iterrows():
                yearData = {
                    "year": int(row["year"]),
                    "reference_year": int(row["reference_year"]),
                    "transportations_modes": {
                        "bicycle": {
                            "percentage": float(row["bicycle_percent"]),
                            "description": "bicycle usage"
                        },
                        "bikesharing": {
                            "percentage": float(row["bikesharing_percent"]),
                            "description": "bike sharing usage"
                        },
                        "by_foot": {
                            "percentage": float(row["by_foot_percent"]),
                            "description": "by foot or walking"
                        },
                        "car": {
                            "percentage": float(row["car_percent"]),
                            "description": "car usage"
                        },
                        "carsharing": {
                            "percentage": float(row["carsharing_percent"]),
                            "description": "car sharing usage"
                        },
                        "motorbike": {
                            "percentage": float(row["motorbike_percent"]),
                            "description": "motorbike/motorcycle/scooter usage"
                        },
                        "public_transport": {
                            "percentage": float(row["public_transport_percent"]),
                            "description": "public transport (U-Bahn, Bus, Straßenbahn) usage"
                        }
                    },
                    "total_percentage": round(row["bicycle_percent"] + row["bikesharing_percent"] + row["by_foot_percent"] + row["car_percent"] + 
                                              row["carsharing_percent"] + row["motorbike_percent"] + row["public_transport_percent"], 0),
                    "trend_analysis": {
                        "active_mobility": round(row["bicycle_percent"] + row["by_foot_percent"], 2),
                        "motorized_private": round(row["car_percent"] + row["motorbike_percent"], 2),
                        "shared_mobility": row["bikesharing_percent"] + row["carsharing_percent"],
                        "public_transport": row["public_transport_percent"]
                    },
                    "metadata": {
                        "city": row["city"],
                        "aggregation_level": row["aggregation_level"],
                        "data_coverage": row["data_coverage"]
                    }
                }

                yearsData.append(yearData)

            data = {
                "metadata": {
                    "dataset": "Vienna Transportation Mode Choice",
                    "description": desc,
                    "time_period": {
                        "start_year": int(df["year"].min()),
                        "end_year": int(df["year"].max())
                    },
                    "city": "Vienna",
                    "country": "Austria",
                    "coverage": "entire city of Vienna, all districts combined",
                    "search_keyword": [
                        "vienna transportation", "modal split", "bicycle usage", "transportation trends"
                    ]
                },
                "stations": yearsData
            }

            with open(dataDir /"transportation_mode_choice.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
    except Exception as e:
        print(f"error transportation_mode_choice.csv/json: {e}")
    
    # 2 FAHRRADABSTELLANLAGEOGD.csv
    try:
        df = pd.read_csv("data/FAHRRADABSTELLANLAGEOGD.csv", sep=",")
        translation = {
            "BEZIRK": "district",
            "ADRESSE": "address",
            "ANZAHL": "bicycle_parking_count",
            "ART_KAT": "facility_type_code",
            "ART_TXT": "facility_type"
        }
        
        df.rename(columns=translation, inplace=True)
        
        mapFacility = {
            0: "Bicycle parking facility",
            1: "Covered bicycle parking facility",
            2: "Bicycle box/garage"
        }
    
        df["facility_type_description"] = df["facility_type_code"].map(mapFacility)
        
        # extract coordinates for handling them easier
        if "SHAPE" in df.columns:
            df["point_geometry_wkt"] = df["SHAPE"].apply(lambda x: extractCoords(x) if pd.notnull(x) else (None, None))
            df["longitude"] = df["point_geometry_wkt"].apply(lambda x: x[0] if x else None)
            df["latitude"] = df["point_geometry_wkt"].apply(lambda x: x[1] if x else None)
        
        df = df.drop(columns=["SHAPE", "FID", "SE_SDO_ROWID", "SE_ANNO_CAD_DATA"])
        
        desc = """# Vienna Bicycle Parking Facilities. This dataset contains locations of bicycle parking facilities in Vienna."""
        
        if type == "normal" or type =="csv":
            (dataDir / "bicycle_parking_facilities.csv").touch()
            df.to_csv(dataDir /"bicycle_parking_facilities.csv", index=False, mode="a", encoding="utf-8")
        if type=="json":
            #json transformation
            parkingFacilities = []

            for _, row in df.iterrows():
                facility = {
                    "district": int(row["district"]),
                    "address": row["address"],
                    "bicycle_parking_count": row["bicycle_parking_count"],
                    "facility_type": {
                        "facility_type_code": row["facility_type_code"],
                        "facility_type": row["facility_type"],
                        "facility_type_description": row["facility_type_description"]
                    },
                    "location": {
                        "coordinates": {
                            "longitude": row["longitude"],
                            "latitude": row["latitude"]
                        },
                        "point_geometry_wkt": row["point_geometry_wkt"],
                    }
                }
                parkingFacilities.append(facility)

            data = {
                "metadata": {
                    "dataset": "Vienna Bicycle Parking Facilities",
                    "description": desc,
                    "total_facilities": len(parkingFacilities),
                    "total_parking_spaces": int(df["bicycle_parking_count"].sum()),
                    "districts_covered": sorted(df["district"].unique().tolist()),
                    "coverage": "entire city of Vienna, all districts combined",
                    "search_keyword": [
                        "bicycle parking vienna", "bikes parking facilities", "fahrradabstellanlagen wien", "district parking"
                    ]
                },
                "facilities": parkingFacilities
            }
            with open(dataDir /"bicycle_parking_facilities.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"error bicycle_parking_facilities.csv/json: {e}")
        
    # 3 radabstellplaetze2023.csv
    try:
        df = pd.read_csv("data/radabstellplaetze2023.csv", sep=";", decimal=",")
        
        df["city"] = "Vienna"
        df["aggregation_level"] = "city_total"
        df["data_coverage"] = "All districts combined"
        
        translation = {
            "YEAR": "year",
            "REF_YEAR": "reference_year",
            "NUMBER": "bicycle_parking_space",
        }
        
        df.rename(columns=translation, inplace=True)
        df = df.drop(columns=["NUTS1", "NUTS2", "NUTS3", "DISTRICT_CODE", "SUB_DISTRICT_CODE"])
        
        desc = """# Vienna Bicycle Parking Spaces 2010-2023 in the whole district of Vienna. This dataset shows the number of bicycle parking spaces in Vienna from 2010-2023. nuts2: viennas state."""

        if type == "csv" or type == "normal":                  
            (dataDir / "bicycle_parking_spaces.csv").touch()
            df.to_csv(dataDir /"bicycle_parking_spaces.csv", index=False, mode="a", encoding="utf-8")

        if type == "json":
            #json transformation
            yearlyData = []

            for _, row in df.iterrows():
                yearEntry = {
                    "year": int(row["year"]),
                    "reference_year": int(row["reference_year"]),
                    "bicycle_parking_space": int(float(row["bicycle_parking_space"])),
                    "growth_from_previous": None
                }
                yearlyData.append(yearEntry)

            for i in range(1, len(yearlyData)):
                prev = yearlyData[i-1]["bicycle_parking_space"]
                curr = yearlyData[i]["bicycle_parking_space"]
                if prev > 0:
                    growth = ((curr-prev)/prev)*100
                    yearlyData[i]["growth_from_previous"] = round(growth,2)
            data = {
                "metadata": {
                    "dataset": "Vienna's Total Bicycle Parking Spaces",
                    "description": desc,
                    "coverage": "entire city of Vienna, all districts combined",
                    "search_keyword": [
                        "bicycle parking vienna", "total bikes parking spaces", "parking capacity wien"
                    ]
                },
                "yearly_data": yearlyData
            }
            with open(dataDir /"bicycle_parking_spaces.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"error bicycle_parking_spaces.csv: {e}")
        
    # 4 RADNETZPLANUNGOGD.csv
    try:
        df = pd.read_csv("data/RADNETZPLANUNGOGD.csv", sep=",")
        translation = {
            "SHAPE": "line_geometry_wkt", # WKT ist GIS Standard - "well-know text"
            "LAENGE": "length_meters",
            "RANG_SUB": "network_level"
        }
        
        df.rename(columns=translation, inplace=True)
        
        mapNetwork = {
            "E": "Basic network, main bicycle routes with highest quality",
            "G": "Core network, main bicycle routes connection",
            None: "Expanded core network for bicycle routes, districts internal connections"
        }
    
        df["network_level_description"] = df["network_level"].map(mapNetwork)
        df = df.drop(columns=["FID", "OBJECTID", "SE_ANNO_CAD_DATA"])
        desc = """# Vienna Bicycle Network Planning. This dataset contains the planned main bicycle network routes in Vienna. network_level: E=Basic network (highest quality), G=Core network, (empty)=Expanded core network; length_meters: Length of the route segment in meters; SHAPE: GIS line geometry (WKT format)."""

        if type == "csv" or type == "normal":           
            (dataDir / "bicycle_network_planning.csv").touch()
            df.to_csv(dataDir /"bicycle_network_planning.csv", index=False, mode="a", encoding="utf-8")
        if type=="json":
            #json transformation
            netWorkSegments = []

            for _, row in df.iterrows():
                segment = {
                    "length_meters": int(row["length_meters"]) if pd.notnull(row["length_meters"]) else 0,
                    "network_type": {
                        "network_level": row["network_level"] if pd.notnull(row["network_level"]) else "N/A",
                        "network_level_description": row["network_level_description"] if pd.notnull(row["network_level_description"]) else "N/A"
                    },
                    "location_line_geometry_wkt": {
                        "line_geometry_wkt": row["line_geometry_wkt"],
                    }
                }
                netWorkSegments.append(segment)

            data = {
                "metadata": {
                    "dataset": "Vienna Bicycle Network Planning",
                    "description": desc,
                    "total_segments": len(netWorkSegments),
                    "total_segments_km": round((df["length_meters"].sum())/1000,2),
                    "coverage": "entire city of Vienna, all districts combined",
                    "search_keyword": [
                        "bicycle network vienna", "plannes bike routes", "cycling infrastructure plannung", "bike routes wkt"
                    ]
                },
                "facilities": netWorkSegments
            }
            with open(dataDir /"bicycle_network_planning.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"error bicycle_network_planning.csv/json: {e}")
        
    # 5 station_information.json
    try:
        with open("data/station_information.json", "r", encoding="utf-8") as f:
            stationsData = json.load(f)
        desc = """# Vienna Mobile Bike Sharing Stations. This dataset  contains information about WienMobil bike sharing stations. capacity: Number of bicycle docks at the station; region_id: Region identifier."""
        stations = stationsData["data"]["stations"]
        
        if type == "json" or type == "normal": 
            llmStations = []
            for station in stations:
                llmStation = {
                    "station_id": station.get("station_id"),
                    "station_name": station.get("name"),
                    "station_name_short": station.get("short_name"),
                    "location": {
                        "latitude": station.get("lat"),
                        "longitude": station.get("lon")
                    },
                    "capacity": station.get("capacity"),
                    "region_id": station.get("region_id"),
                    "description": f"Bike sharing station {station.get('name')} has {station.get('capacity')} docks.",
                    "data_type": "bike sharing station",
                    "coordinates_text": f"{station.get('lat')}, {station.get('lon')}"
                }

                llmStations.append(llmStation)
            
            data = {
                "metadata": {
                    "dataset": "WienMobil Bike Sharing Stations",
                    "description": desc,
                    "total_stations": len(llmStations),
                    "search_keyword": [
                        "bike sharing", "Wien Mobil", "bicycle", "sharing station"
                    ]
                },
                "stations": llmStations
            }

            with open(dataDir /"bicycle_sharing_stations.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)


        if type == "csv":
            df = pd.DataFrame(stations)
            translation = {
                "station_id": "station_id",
                "name": "station_name",
                "short_name": "station_name_abbrevation",
                "lat": "latitude",
                "lon": "longitude",
                "region_id": "region_id",
                "capacity": "bicycle_capacity",
            }
            
            df.rename(columns=translation, inplace=True)
            
            (dataDir / "bicycle_sharing_stations.csv").touch()
            df.to_csv(dataDir /"bicycle_sharing_stations.csv", index=False, mode="a", encoding="utf-8")
    except Exception as e:
        print(f"error bicycle_sharing_stations.csv: {e}")
        
    # 6 RADGRAETZELOGD.csv
    try:
        df = pd.read_csv("data/RADGRAETZELOGD.csv", sep=",")
        translation = {
            "SHAPE":"point_geometry_wkt",
            "BEZEICHNUNG": "location_name",
            "ADRESSE": "address",
            "PLZ": "postal_code",
            "WEBLINK1": "website",
            "TYP": "cargo_bike_type",
            "STATUS": "status"
        }
        
        df.rename(columns=translation, inplace=True)
        
        if "RECHTSWERT_WGS84" in df.columns and "HOCHWERT_WGS84" in df.columns:
            df["longitude"] = df["RECHTSWERT_WGS84"]
            df["latitude"] = df["HOCHWERT_WGS84"]
        
        dropCol = ["RECHTSWERT_WGS84", "HOCHWERT_WGS84", "FID", "OBJECTID", "UNIQUEID", "ICON"]
        df = df.drop(columns=[col for col in dropCol if col in df.columns])
        
        
        desc = """# Vienna Neighborhood Cargo Bikes (Grätzlräder). This dataset contains locations of shared cargo bikes in Vienna neighborhoods. These are heavy-duty bicycles available for borrowing by residents. status: Aktiv = Active."""
        
        if type == "csv" or type == "normal":
            (dataDir / "neighborhood_cargo_bikes.csv").touch()
            df.to_csv(dataDir /"neighborhood_cargo_bikes.csv", index=False, mode="a", encoding="utf-8")
        if type=="json":
            #json transformation
            cargoBikes = []

            for _, row in df.iterrows():
                cargoBike = {
                    "postal_code": int(row["postal_code"]),
                    "location_name": row["location_name"],
                    "address": row["address"],
                    "website": row["website"],
                    "cargo_bike_type": {
                        "cargo_bike_type": row["cargo_bike_type"],
                        "status": row["status"]
                    },
                    "location": {
                        "coordinates": {
                            "longitude": row["longitude"],
                            "latitude": row["latitude"]
                        },
                        "point_geometry_wkt": row["point_geometry_wkt"],
                    }
                }
                cargoBikes.append(cargoBike)

            data = {
                "metadata": {
                    "dataset": "Vienna Neighborhood Cargo Bikes (Grätzlräder)",
                    "description": desc,
                    "total_locations": len(cargoBikes),
                    "active_locations": int((df["status"]=="Aktiv").sum()),
                    "postal_codes_covered": sorted(df["postal_code"].dropna().unique().tolist()),
                    "service_type": "community cargo bike sharing for borrowing by residents",
                    "search_keyword": [
                        "cargo bike vienna", "Grätzlrad", "shared cargo bicycle", "heavy duty bicycle", "neighborhood bike sharing"
                    ]
                },
                "cargo_bikes": cargoBikes
            }
            with open(dataDir /"neighborhood_cargo_bikes.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"error neighborhood_cargo_bikes.csv: {e}")
      
    # 7 RADSERVICEOGD.csv
    try:
        df = pd.read_csv("data/RADSERVICEOGD.csv", sep=",")
        translation = {
            "BEZEICHNUNG": "facility_name",
            "ADRESSE": "address",
            "PLZ": "postal_code",
            "WEBLINK1": "website",
            "STATUS": "status",
            "BETREIBER": "operator",
            "VERFUEGBARKEIT": "availability_code",
            "VERFUEGBARKEIT_TXT": "availability_text"
        }
        
        df.rename(columns=translation, inplace=True)
        
        if "RECHTSWERT_WGS84" in df.columns and "HOCHWERT_WGS84" in df.columns:
            df["longitude"] = df["RECHTSWERT_WGS84"]
            df["latitude"] = df["HOCHWERT_WGS84"]
            
        if "ICON" in df.columns:
            mapIcon = {
                "Werkzeug": "Bicycle service station with tools",
                "Pumpe": "Air pump",
                "Schlauchautomat": "Inner tube vending machine"
            }
            df["facility_type"] = df["ICON"].map(mapIcon)
        
        if "SHAPE" in df.columns:
            df["point_geometry_wkt"] = df["SHAPE"].apply(lambda x: extractCoords(x) if pd.notnull(x) else (None, None))
        df = df.drop(columns=["SHAPE", "FID", "OBJECTID", "UNIQUEID", "RECHTSWERT_WGS84", "HOCHWERT_WGS84", "ICON"])
        desc = """# Vienna Bicycle Service Facilities. This dataset contains locations of active bicycle service facilities in Vienna. Includes: Air pumps, service stations with tools, and inner tube vending machines."""

        if type == "csv" or type == "normal":
            (dataDir / "bicycle_service_facilities.csv").touch()
            df.to_csv(dataDir /"bicycle_service_facilities.csv", index=False, mode="a", encoding="utf-8")
        if type=="json":
            #json transformation
            serviceFacilities = []

            for _, row in df.iterrows():
                sFacility = {
                    "facility_type": row["facility_type"], # translation to engluish
                    "operator": row["operator"] if pd.notnull(row["operator"]) else "N/A",
                    "address": row["address"],
                    "postal_code": row["postal_code"],
                    "point_geometry_wkt": row["point_geometry_wkt"]
                }
                serviceFacilities.append(sFacility)

            data = {
                "metadata": {
                    "dataset": "Vienna Bicycle Service Facilities",
                    "description": desc,
                    "total_locations": len(serviceFacilities),
                    "facility_types_distribution": df["facility_type"].value_counts().to_dict(),
                    "search_keyword": [
                        "bike service vienna", "air pump bike", "bicycle repair station", "bicycle maintenance", "inner tube vending"
                    ]
                },
                "service_facilities": serviceFacilities
            }
            with open(dataDir /"bicycle_service_facilities.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"error bicycle_service_facilities.csv/json: {e}")
        
    # 8 UBAHNHALTOGD.csv
    try:
        df = pd.read_csv("data/UBAHNHALTOGD.csv", sep=",")
        
        translation = {
            "LINFO": "subway_line",
            "HTXT": "station_name",
            "HBEM": "additional_information",
            "EROEFFNUNG_JAHR": "opening_year",
            "EROEFFNUNG_MONAT": "opening_month"
        }   
        
        df.rename(columns=translation, inplace=True)
        
        if "SHAPE" in df.columns:
            df["point_geometry_wkt"] = df["SHAPE"].apply(lambda x: extractCoords(x) if pd.notnull(x) else (None, None))
            df["longitude"] = df["point_geometry_wkt"].apply(lambda x: x[0] if x else None)
            df["latitude"] = df["point_geometry_wkt"].apply(lambda x: x[1] if x else None)
        
        df = df.drop(columns=["SHAPE", "FID", "OBJECTID", "HSTNR", "SE_ANNO_CAD_DATA"])
        
        desc = """# Vienna Subway Stations. Subway_line: U-Bahn line number (1-6)"""

        if type == "csv" or type == "normal":          
            (dataDir / "vienna_subway_stations.csv").touch()
            df.to_csv(dataDir /"vienna_subway_stations.csv", index=False, mode="a", encoding="utf-8")

        if type == "json":
            # JSON transformation
            subway_stations = []
            
            for _, row in df.iterrows():
                station = {
                    "station_name": row["station_name"] if pd.notnull(row["station_name"]) else None,
                    "subway_line": {
                        "line_name": f"U{int(row['subway_line'])}" if pd.notnull(row["subway_line"]) else None
                    },
                    "opening_info": {
                        "opening_date": f"{int(row['opening_month'])}/{int(row['opening_year'])}" if pd.notnull(row["opening_year"]) and pd.notnull(row["opening_month"]) else None
                    },
                    "coordinates": {
                        "longitude": row["longitude"] if pd.notnull(row["longitude"]) else None,
                        "latitude": row["latitude"] if pd.notnull(row["latitude"]) else None
                    },
                }
                subway_stations.append(station)
            
            line_counts = df["subway_line"].value_counts().to_dict()
            opening_years = sorted(df["opening_year"].dropna().unique().tolist())
            
            data = {
                "metadata": {
                    "dataset": "Vienna Subway (U-Bahn) Stations",
                    "description": "Vienna U-Bahn stations with locations, line assignments, and opening dates",
                    "total_stations": len(subway_stations),
                    "lines_distribution": {f"U{k}": v for k, v in line_counts.items()},
                    "opening_years_range": {
                        "first_opening": int(min(opening_years)) if opening_years else None,
                        "latest_opening": int(max(opening_years)) if opening_years else None,
                        "all_years": [int(year) for year in opening_years]
                    },
                    "transport_system": "Wiener Linien U-Bahn",
                    "lines_explained": {
                        1: "U1: Oberlaa - Leopoldau",
                        2: "U2: Seestadt - Karlsplatz",
                        3: "U3: Ottakring - Simmering", 
                        4: "U4: Hütteldorf - Heiligenstadt",
                        5: "U5: in planning",
                        6: "U6: Siebenhirten - Floridsdorf"
                    }
                },
                "search_keywords": [
                    "vienna subway stations", "u-bahn wien", "public transport vienna", "ubahn stations","wiener linien", "underground vienna"
                ],
                "stations": subway_stations
            }

            with open(dataDir /"vienna_subway_stations.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"error vienna_subway_stations.csv/json: {e}")

    # 9 OEAMTC_BICYCLE_Stations.json
    try:
        with open("data/2026-01-16T145254_OEAMTC_BICYCLE_Stations.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        
        desc = """# ÖAMTC Bicycle Service Stations in Vienna. This dataset contains ÖAMTC (Austrian automobile club) bicycle service stations across Vienna. These stations provide tools, air pumps, and repair facilities for cyclists."""
        
        if type == "json" or type == "normal":
            stations = data.get("results", [])#

            viennaStations = []
            
            for station in stations:
                addresses = station.get("data", {}).get("addresses", [{}])[0] if station.get("data", {}).get("addresses") else {}
                county = addresses.get("county", "")
                city = addresses.get("city", "")

                isVienna = (
                    county == "Wien" or city == "Wien" or 
                    (isinstance(city, str) and city.isdigit() and 1000 <= int(city) <= 1230) or  # Wiener PLZ
                    "Wien" in str(county) or "Wien" in str(city)
                )
                if isVienna:
                    viennaStations.append(station)
            
            optimizedStations=[]

            for station in viennaStations:
                header = station.get("data", {}).get("header", {})
                addresses = station.get("data", {}).get("addresses", [{}])[0] if station.get("data", {}).get("addresses") else {}
                operator = station.get("data", {}).get("operator", {})
                computed = station.get("computed", {})

                longitude = None
                latitude = None
                
                # check diff coordinates
                if addresses and "longitude" in addresses and "latitude" in addresses:
                    longitude = addresses.get("longitude")
                    latitude = addresses.get("latitude")
                elif station.get("data", {}).get("geoData", {}).get("coordinates"):
                    coords = station.get("data", {}).get("geoData", {}).get("coordinates")[0]
                    longitude = coords.get("longitude")
                    latitude = coords.get("latitude")
                
                postal_code = addresses.get("postalCode")
                if not postal_code and isinstance(addresses.get("city"), str) and addresses.get("city").isdigit():
                    postal_code = addresses.get("city")

                optimizedStation = {
                    "station_id": header.get("id"),
                    "station_name": computed.get("displayName", header.get("names", [{}])[0].get("value") if header.get("names") else None),
                    "operator": {
                        "company": operator.get("companyName"),
                        "branch": operator.get("branchName")
                    },
                    "location": {
                        "address": {
                            "street": f"{addresses.get('street', '')} {addresses.get('houseNumber', '')}".strip(),
                            "postal_code": addresses.get("postalCode")
                        },
                        "coordinates": {
                            "longitude": longitude,
                            "latitude": latitude
                        }
                    },
                    "availability": {
                        "open_all_day": computed.get("openingInformation", {}).get("openAllDay", False)
                    }
                }
                optimizedStations.append(optimizedStation)
                
            data = {
                "metadata": {
                    "dataset": "ÖAMTC (Austrian automobile club) Bicycle Service Stations",
                    "description": desc,
                    "text": "Die ÖAMTC Fahrrad-Station schafft Abhilfe für kleinere technische Gebrechen am Fahrrad. Mit Aufhängevorrichtung für Fahrräder sowie Luftpumpe und Werkzeug wie Inbus- und Schraubenschlüssel bzw. Reifenheber.",
                    "total_stations": len(optimizedStations),
                    "geographic_coverage": "Vienna",
                    "service_type": "Bicycle repair and maintenance stations",
                },
                "search_keywords": [
                    "öamtc bicycle station", "bicycle repair austria", "fahrrad service station", "bike repair öamtc", "cycling service points"
                ],
                "stations": optimizedStations
            }
                
            with open(dataDir /"oeamtc_bicycle_stations.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        
        if type == "csv":
            stations = data.get("results", [])
            
            csvData = []
            for station in stations:
                header = station.get("data", {}).get("header", {})
                addresses = station.get("data", {}).get("addresses", [{}])[0] if station.get("data", {}).get("addresses") else {}
                city = addresses.get("city", "")
                county = addresses.get("county", "")
                postal_code = addresses.get("postalCode", "")
                
                is_vienna = (
                    city == "Wien" or county == "Wien" or 
                    str(county).lower() == "wien" or str(city).lower() == "wien" or
                    (str(postal_code).isdigit() and 1000 <= int(postal_code) <= 1230)
                )
                if is_vienna:
                    computed = station.get("computed", {})

                    longitude = addresses.get("longitude")
                    latitude = addresses.get("latitude")
                    if not longitude and station.get("data", {}).get("geoData", {}).get("coordinates"):
                        coords = station.get("data", {}).get("geoData", {}).get("coordinates")[0]
                        longitude = coords.get("longitude")
                        latitude = coords.get("latitude")
                    
                    csv_row = {
                        "station_id": header.get("id"),
                        "station_name": computed.get("displayName"),
                        "operator_company": "ÖAMTC",
                        "address":f"{addresses.get('street','')} {addresses.get('houseNumber','')}".strip(),
                        "city": addresses.get("city"),
                        "postal_code": addresses.get("postalCode"),
                        "county": addresses.get("county"),
                        "country": addresses.get("country"),
                        "longitude": longitude,
                        "latitude": latitude,
                        "open_all_day": computed.get("openingInformation", {}).get("openAllDay", False),
                        "accessibility": station.get("data", {}).get("accessible", {}).get("accessible", {}).get("isAccessible", False),
                        "last_updated": header.get("lastUpdated")
                    }
                    csvData.append(csv_row)
            
            df = pd.DataFrame(csvData)
            
            (dataDir / "oeamtc_bicycle_stations.csv").touch()
            df.to_csv(dataDir / "oeamtc_bicycle_stations.csv", index=False, mode="a", encoding="utf-8")
            
    except Exception as e:
        print(f"Error processing OEAMTC_BICYCLE_Stations.json: {e}")
            
createReadableFiles(type="json")