import grpc
from concurrent import futures
import file_upload_pb2
import file_upload_pb2_grpc
import os

class FileServiceServicer(file_upload_pb2_grpc.FileServiceServicer):
    def UploadFile(self, request_iterator, context):
        filename = None
        file_path = None

        try:
            for i, chunk in enumerate(request_iterator):
                if i == 0:
                    filename = chunk.filename
                    if not filename:
                        return file_upload_pb2.UploadStatus(
                            success=False,
                            message="Filename missing!"
                        )
                    file_path = os.path.join("uploads", filename)
                    os.makedirs("uploads", exist_ok=True)
                    f = open(file_path, "wb")
                f.write(chunk.content)
            f.close()

            return file_upload_pb2.UploadStatus(
                success=True,
                message=f"File '{filename}' uploaded successfully!"
            )

        except Exception as e:
            return file_upload_pb2.UploadStatus(
                success=False,
                message=f"Upload failed: {str(e)}"
            )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    file_upload_pb2_grpc.add_FileServiceServicer_to_server(FileServiceServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("🚀 Server started on port 50051")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
