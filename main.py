import os
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from supabase import create_client
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="SmartGuard Ambiental API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Faltan variables de entorno de Supabase")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


class SensorData(BaseModel):
    temperatura: float
    humedad: float
    distancia: float
    estado_led: str


@app.get("/")
def home():
    return {"message": "SmartGuard Ambiental API funcionando"}


@app.post("/sensor-data")
def guardar_sensor_data(data: SensorData):
    try:
        registro = {
            "temperatura": data.temperatura,
            "humedad": data.humedad,
            "distancia": data.distancia,
            "estado_led": data.estado_led,
        }

        respuesta = supabase.table("sensor_logs").insert(registro).execute()

        return {
            "ok": True,
            "message": "Dato guardado correctamente",
            "data": respuesta.data,
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.get("/sensor-data")
def obtener_sensor_data():
    try:
        respuesta = (
            supabase
            .table("sensor_logs")
            .select("*")
            .order("created_at", desc=True)
            .limit(20)
            .execute()
        )

        return {
            "ok": True,
            "data": respuesta.data,
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))