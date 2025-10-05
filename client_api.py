from flask import Flask, request
from flask_cors import CORS
import grpc
import file_upload_pb2
import file_upload_pb2_grpc
import os

app = Flask(__name__)
CORS(app)  # Enable CORS

def file_chunks(file_obj, filename, chunk_size=1024*1024):
    """
    Generator that yields FileChunk messages.
    First chunk contains filename + data,
    subsequent chunks only contain content.
    """
    first = True
    while True:
        piece = file_obj.read(chunk_size)
        if not piece:
            break
        if first:
            yield file_upload_pb2.FileChunk(filename=filename, content=piece)
            first = False
        else:
            yield file_upload_pb2.FileChunk(content=piece)

@app.route("/upload", methods=["POST"])
def upload():
    try:
        uploaded_file = request.files["file"]
        filename = uploaded_file.filename

        # Connect to gRPC server
        channel = grpc.insecure_channel("10.0.0.2:50051")
        stub = file_upload_pb2_grpc.FileServiceStub(channel)

        # Stream file chunks to gRPC server
        response = stub.UploadFile(file_chunks(uploaded_file.stream, filename))

        return {"success": response.success, "message": response.message}

    except Exception as e:
        return {"success": False, "message": str(e)}, 500

if __name__ == "__main__":
    app.run(port=8080)
