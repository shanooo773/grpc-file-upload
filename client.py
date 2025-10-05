import grpc
import file_upload_pb2
import file_upload_pb2_grpc

CHUNK_SIZE = 64 * 1024  # 64KB

def file_chunks(filename):
    with open(filename, "rb") as f:
        first_chunk = True
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            if first_chunk:
                yield file_upload_pb2.FileChunk(filename=filename, content=chunk)
                first_chunk = False
            else:
                yield file_upload_pb2.FileChunk(content=chunk)


def run():
    channel = grpc.insecure_channel("localhost:50051")
    stub = file_upload_pb2_grpc.FileServiceStub(channel)

    filename = "example.txt"  # change to any file you want to upload
    response = stub.UploadFile(file_chunks(filename))
    print(f"✅ Server response: {response.message}")


if __name__ == "__main__":
    run()
