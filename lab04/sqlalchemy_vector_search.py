import os

import numpy as np
from pgvector.sqlalchemy import Vector
from sqlalchemy import Integer, String, create_engine, select
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

VECTOR_LENGTH = 512
DEMO_IMAGE_COUNT = 100


class Base(DeclarativeBase):
    pass


class Images(Base):
    __tablename__ = "images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    image_path: Mapped[str] = mapped_column(String(256), nullable=False)
    image_embedding: Mapped[list[float]] = mapped_column(Vector(VECTOR_LENGTH))


def main() -> None:
    db_url = URL.create(
        drivername="postgresql+psycopg",
        username="postgres",
        password=os.getenv("POSTGRES_PASSWORD", "password"),
        host="localhost",
        port=5555,
        database="similarity_search_service_db",
    )
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        has_images = session.scalar(select(Images.id).limit(1)) is not None
        if not has_images:
            rng = np.random.default_rng(seed=42)
            session.add_all(
                Images(
                    image_path=f"image_{index}.jpg",
                    image_embedding=rng.random(VECTOR_LENGTH).tolist(),
                )
                for index in range(DEMO_IMAGE_COUNT)
            )
            session.commit()

        reference = session.scalars(select(Images).order_by(Images.id).limit(1)).one()
        distance = Images.image_embedding.cosine_distance(reference.image_embedding)
        nearest_images = session.execute(
            select(Images, distance.label("distance"))
            .order_by(distance)
            .limit(10)
        ).all()

        print(f"Reference image: {reference.image_path}")
        print("10 nearest images (cosine distance; lower is more similar):")
        for image, distance in nearest_images:
            print(f"  {image.image_path}: {distance:.4f}")


if __name__ == "__main__":
    main()
