# import json
# import copy

# SYSTEM_MESSAGE = (
#     "You are a senior security engineer identifying the exact lines and code elements "
#     "where a security vulnerability exists in the provided implementation."
# )

# def convert_record_to_chat(record):
#     """
#     Convert one statement_localization_detection record
#     into Qwen-style chat format and remove reviewed_hotspots.
#     """

#     # Build user message
#     user_content = (
#         record["problem_statement"].strip()
#         + "\n\nHere is the code:\n\n"
#         + record["input"]["code"]
#     )

#     # Deep copy output so we can safely modify it
#     output_copy = copy.deepcopy(record["output"])

#     # Remove reviewed_hotspots if present
#     output_copy.pop("reviewed_hotspots", None)

#     # Assistant content = cleaned output JSON (string)
#     assistant_content = json.dumps(output_copy, ensure_ascii=False)

#     return {
#         "messages": [
#             {
#                 "role": "system",
#                 "content": SYSTEM_MESSAGE
#             },
#             {
#                 "role": "user",
#                 "content": user_content
#             },
#             {
#                 "role": "assistant",
#                 "content": assistant_content
#             }
#         ]
#     }

# def convert_jsonl(input_path, output_path):
#     """
#     Read input JSONL, convert each statement_localization_detection record,
#     and write chat-format JSONL.
#     """
#     with open(input_path, "r", encoding="utf-8") as fin, \
#          open(output_path, "w", encoding="utf-8") as fout:

#         for line in fin:
#             line = line.strip()
#             if not line:
#                 continue

#             record = json.loads(line)

#             # Only process statement localization
#             if record.get("task") != "statement_localization_detection":
#                 continue

#             chat_record = convert_record_to_chat(record)
#             fout.write(json.dumps(chat_record, ensure_ascii=False) + "\n")


# if __name__ == "__main__":
#     convert_jsonl(
#         input_path="/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/statement_localization/statement_localization_tasks_with_response.jsonl",
#         output_path="./statement_localization/sft_statement_localization_chat.jsonl"
#     )


import os

def merge_jsonl_files(input_files, output_file):
    """
    Merge multiple JSONL files into one output JSONL file.
    """
    with open(output_file, "w", encoding="utf-8") as fout:
        for file_path in input_files:
            with open(file_path, "r", encoding="utf-8") as fin:
                for line in fin:
                    line = line.strip()
                    if line:
                        fout.write(line + "\n")

if __name__ == "__main__":
    files_to_merge = [
        "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/business_logic/sft_business_logic_policy_chat.jsonl",
        "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/multi_file/sft_vulnerability_detection_multifile_chat.jsonl",
        "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/vulnetability_detection/sft_vulnerability_detection_chat.jsonl",
        "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/statement_localization/sft_statement_localization_chat.jsonl"
    ]
    output_path = "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/SFT_final_data.jsonl"
    merge_jsonl_files(files_to_merge, output_path)
    print(f"Merged {len(files_to_merge)} files into {output_path}")