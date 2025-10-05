from sqlalchemy import create_engine, Column, Integer, String, Sequence
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://user:password@localhost:5432/exoplanets"

Base = declarative_base()

class Exoplanet(Base):
    __tablename__ = 'exoplanets'
    
    id = Column(Integer, Sequence('exoplanet_id_seq'), primary_key=True)
    name = Column(String(50))
    distance = Column(Integer)
    planet_type = Column(String(50))
    discovery_year = Column(Integer)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_exoplanet_by_id(exoplanet_id: int):
    db = next(get_db())
    return db.query(Exoplanet).filter(Exoplanet.id == exoplanet_id).first()

def get_all_exoplanets():
    db = next(get_db())
    return db.query(Exoplanet).all()

def create_exoplanet(name: str, distance: int, planet_type: str, discovery_year: int):
    db = next(get_db())
    new_exoplanet = Exoplanet(name=name, distance=distance, planet_type=planet_type, discovery_year=discovery_year)
    db.add(new_exoplanet)
    db.commit()
    db.refresh(new_exoplanet)
    return new_exoplanet