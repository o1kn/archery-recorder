Đề bài phân tích yêu cầu và thiết kế sản phẩm phần mềm theo phương pháp COMET với việc sử dụng UML.

Sinh viên thực hiện làm theo nhóm 4-5 người:

Chủ đề:

Thiết kế kiến trúc và chi tiết cho sản phậm hệ thống ghi nhận kết quả của các kỳ thi đấu bắn cung tại các giải thi đấu olympic khu vực với số vận động viên tham gia là khoảng 100 người.

Yêu cầu thực hiện:

Nhiệm vụ 1: Tìm hiểu yêu cầu

1. Lập tài liệu phân tích yêu cầu nghiệp vụ - Business Requirement Document

2. Phân tích Business Process Workflow và mô tả bằng Business Process Notation hoặc Activity Diagram Notation.

3. Thực hiện quá trình xây dựng mô hình yêu cầu - Requirement Modeling với kết quả là Use-case Diagram về các trường hợp sử dụng của hệ thống định phát triển.

4. Thực hiện viết mô tả use-case (use-case description) cho các use-cases đã phân tích ở bước 3.

5. Thực hiện mô tả các giao diện của sản phẩm gồm cả giao diện người sử dụng, giao diện hệ thống bên ngoài như giao diện phần mềm, giao diện phần cứng và giao diện giao tiếp với các hệ thống khác nếu có.

6. Lập danh sách các đặc điểm phi chức năng và các đặc điểm chất lượng mang tính quyết định cho sản phẩm.

Nhiệm vụ 2: Thực hiện quá trình xây dựng mô hình phân tích - Analysis Modeling

7. Xác định đối tượng và các lớp đối tượng có trong hệ thống, bao gồm các lớp đối tượng biên, lớp đối tượng lưu trữ dữ liệu, lớp đối tượng liên kết điều khiển.

7.a. Phân tích tĩnh - Static Analysis

7.a.1. Vẽ biểu đồ Contextual Diagram, External and Boundary Class Diagram.

7.a.2. Phân tích yêu cầu về dữ liệu, xây dựng mô tả quan hệ giữa các thực thể lưu trữ dữ liệu bằng cách vẽ biểu đồ Entity Class Diagram.

7.a.3. Liệt kê các lớp đối tượng và phân loại của các lớp đối tượng điều khiển dưới dạng sơ đồ cây phân cấp thứ bậc.

7.b. Phân tích động - Dynamic Analysis

7.b.1. Phân tích các tương tác động từ actor vào các use-cases dẫn tới sự tham gia của các đối tượng trong việc phục vụ hoàn thành trả lời kết quả cho các tương tác này. Từ đó, vẽ các biểu đồ tương tác communication diagrams để mô tả tất các các tương tác đã tìm được. (Có thể vẽ các biểu đồ sequence diagram, nhưng sẽ bắt buộc phải tạo thêm phiên bản communication diagram tương ứng).

7.b.2. Phân tích các biến đổi động của các đối tượng điều khiển phụ thuộc trạng thái - state-dependent control object - từ đó vẽ các biểu độ state diagrams và cập nhật các biểu đồ communication diagrams liên quan đến đối tượng đó.

Nhiệm vụ 3: Thực hiện quá trình thiết kế - Design Modeling

8. Thực hiện tích hợp các biểu đồ Communication Diagram để tạo thành kiến trúc sơ bộ ban đầu của sản phẩm.

9. Thực hiện ra các quyết định thiết kế và biến đổi các biểu đồ liên quan ở giai đoạn phân tích thành các biểu đồ ở giai đoạn thiết kế.

10. Thực hiện đánh giá thiết kế và đưa ra bản thiết kế cải thiện sau đánh giá.

11. Tổng kết thiết kế kiến trúc với ít nhất 3 góc nhìn bằng các biểu đồ liên quan ứng với từng góc nhìn.

12. Thực hiện lập các đặc tả lớp đối tượng chi tiết, thiết kế chi tiết cho các lớp đối tượng đã xác định, có thể bổ sung thêm các lớp đối tượng mới nếu có.

13. Phân nhóm các biểu đồ hoàn thiện thành nhóm biểu đồ PIM và nhóm biểu đồ PSM.

==== English version ====
SWD392 Course Project Topics
Project Prompt: Requirements Analysis and Software Product Design using the COMET methodology with UML.
Project Topics:
Architectural and detailed design for a competition result recording system for archery events at regional Olympic tournaments with approximately 100 participating athletes.
Project Requirements & Tasks:
Task 1: Requirements Gathering (Requirement Modeling)
Prepare a Business Requirement Document (BRD).
Analyze the Business Process Workflow and describe it using Business Process Model and Notation (BPMN) or Activity Diagram Notation.
Perform the Requirement Modeling process, resulting in a Use-Case Diagram illustrating the use cases of the target system.
Write Use-Case Descriptions for the use cases identified in Step 3.
Describe the product's interfaces, including user interfaces (UI) and external system interfaces (such as software interfaces, hardware interfaces, and communication interfaces with other systems, if applicable).
Compile a list of non-functional requirements and critical quality attributes for the product.
Task 2: Analysis Modeling
7. Identify the objects and object classes within the system, including Boundary classes, Entity classes, and Control classes.
7.a. Static Analysis:
7.a.1. Draw the Context Diagram and the External and Boundary Class Diagram.
7.a.2. Analyze data requirements and model the relationships between data storage entities by drawing the Entity Class Diagram.
7.a.3. List and categorize the control classes in the form of a hierarchical tree diagram.
7.b. Dynamic Analysis:
7.b.1. Analyze dynamic interactions from actors to use cases that trigger object participation to fulfill and return results for these interactions. Based on this, draw Communication Diagrams to depict all identified interactions. (Sequence diagrams may be drawn, but corresponding Communication Diagrams must also be created).
7.b.2. Analyze the dynamic state transitions of state-dependent control objects, draw their corresponding State Diagrams, and update the related Communication Diagrams for those objects.
Task 3: Design Modeling
8. Integrate the Communication Diagrams to form the initial preliminary software architecture of the product.
9. Make design decisions and transform the relevant analysis-phase diagrams into design-phase diagrams.
10. Evaluate the design and propose an improved design based on the evaluation.
11. Summarize the architectural design from at least three viewpoints using the corresponding diagrams for each viewpoint.
12. Write detailed class specifications and perform detailed design for the identified object classes (new object classes may be added if necessary).
13. Categorize the finalized diagrams into Platform-Independent Model (PIM) and Platform-Specific Model (PSM) groups.
