import requests
from typing import List, Optional, Dict, Any

class APIClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url

    # Методы для студентов
    def get_students(self, group_id: Optional[int] = None, science_id: Optional[int] = None) -> List[Dict]:
        params = {}
        if group_id is not None:
            params['group_id'] = group_id
        if science_id is not None:
            params['science_id'] = science_id

        response = requests.get(f"{self.base_url}/api/students", params=params)
        response.raise_for_status()
        return response.json()

    def create_student(self, student_data: Dict) -> Dict:
        response = requests.post(f"{self.base_url}/api/students", json=student_data)
        response.raise_for_status()
        return response.json()

    def update_student(self, student_id: int, student_data: Dict) -> Dict:
        response = requests.put(f"{self.base_url}/api/students/{student_id}", json=student_data)
        response.raise_for_status()
        return response.json()

    def delete_student(self, student_id: int) -> bool:
        response = requests.delete(f"{self.base_url}/api/students/{student_id}")
        response.raise_for_status()
        return response.status_code == 200

    def get_statistics(self) -> Dict:
        response = requests.get(f"{self.base_url}/api/statistics")
        response.raise_for_status()
        return response.json()

    # Методы для групп
    def get_groups(self) -> List[Dict]:
        response = requests.get(f"{self.base_url}/api/groups")
        response.raise_for_status()
        return response.json()

    def create_group(self, group_data: Dict) -> Dict:
        response = requests.post(f"{self.base_url}/api/groups", json=group_data)
        response.raise_for_status()
        return response.json()

    def update_group(self, group_id: int, group_data: Dict) -> Dict:
        response = requests.put(f"{self.base_url}/api/groups/{group_id}", json=group_data)
        response.raise_for_status()
        return response.json()

    def delete_group(self, group_id: int) -> bool:
        response = requests.delete(f"{self.base_url}/api/groups/{group_id}")
        response.raise_for_status()
        return response.status_code == 200

    # Методы для научных направлений
    def get_sciences(self) -> List[Dict]:
        response = requests.get(f"{self.base_url}/api/sciences")
        response.raise_for_status()
        return response.json()

    def create_science(self, science_data: Dict) -> Dict:
        response = requests.post(f"{self.base_url}/api/sciences", json=science_data)
        response.raise_for_status()
        return response.json()

    def update_science(self, science_id: int, science_data: Dict) -> Dict:
        response = requests.put(f"{self.base_url}/api/sciences/{science_id}", json=science_data)
        response.raise_for_status()
        return response.json()

    def delete_science(self, science_id: int) -> bool:
        response = requests.delete(f"{self.base_url}/api/sciences/{science_id}")
        response.raise_for_status()
        return response.status_code == 200

    def get_curses(self) -> List[Dict]:
        response = requests.get(f"{self.base_url}/api/curses")
        response.raise_for_status()
        return response.json()

    def create_curs(self, curs_data: Dict) -> Dict:
        response = requests.post(f"{self.base_url}/api/curses", json=curs_data)
        response.raise_for_status()
        return response.json()

    def update_curs(self, curs_id: int, curs_data: Dict) -> Dict:
        response = requests.put(f"{self.base_url}/api/curses/{curs_id}", json=curs_data)
        response.raise_for_status()
        return response.json()

    def delete_curs(self, curs_id: int) -> bool:
        response = requests.delete(f"{self.base_url}/api/curses/{curs_id}")
        response.raise_for_status()
        return response.status_code == 200

    def get_curs_statistics(self) -> Dict:
        response = requests.get(f"{self.base_url}/api/statistics/curs")
        response.raise_for_status()
        return response.json()

    def get_science_statistics(self) -> Dict:
        response = requests.get(f"{self.base_url}/api/statistics/science")
        response.raise_for_status()
        return response.json()

    def get_group_statistics(self) -> Dict:
        response = requests.get(f"{self.base_url}/api/statistics/groups")
        response.raise_for_status()
        return response.json()