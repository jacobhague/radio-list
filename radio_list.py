import re
import pandas as pd
import requests

class RadioList:
    
    def __init__(self):

        self.columns = ['URL', 'Name', 'Genre', 'Language', 'Bitrate', 'Favourite']
        self.stations = pd.DataFrame(columns=self.columns)

    def read_file(self, file_name):
        """Read a text file into this RadioList"""

        with open(file_name, 'r', encoding='utf-8') as file:
            lines = file.readlines()[4:]

            for line in lines:

                data_list = re.findall(r'"(.*?)"', line)

                if(len(data_list) == 0):
                    break

                data = data_list[0]
                params = data.split('|')
                params[0] = params[0].strip()

                self.stations.loc[len(self.stations)] = params

    def merge(self, new_radio_list):
        """Merge another RadioList object with this one"""

        self.stations = pd.concat([self.stations, new_radio_list.stations], ignore_index=True)
        self.stations = self.stations.drop_duplicates(subset='Name')


    def merge_from_file(self, new_file_name):
        """Read the new file into an object and merge that, it is easier this way"""

        new_list = RadioList()
        new_list.read_file(new_file_name)
        self.merge(new_list)


    def write_file(self, file_name):
        """Write this RadioList to a file"""

        with open(file_name, 'w', encoding='utf-8') as file:

            length = len(self.stations)

            file.write("""SiiNunit
{
live_stream_def : hello.world {
stream_data: """ + str(length) + '\n')
            
            counter = 0
            
            for _, row in self.stations.iterrows():

                row_list = row.tolist()
                new_line = '|'.join(row_list)
                file.write(f' stream_data[{counter}]: "{new_line}"\n')
                counter += 1

            file.write("""}
        
}""")

    def is_url_responsive(self, url, timeout=3):
        """Helper function for clean"""


        try:
            response = requests.head(url, timeout=timeout)
            return response.status_code == 200
        except requests.RequestException:
            return False

    def clean(self):
        """Check if all radio stations are still active"""

        temp = pd.DataFrame(columns=self.columns)

        for _, row in self.stations.iterrows():

            print(f'Checking: {row['Name']}')

            if (self.is_url_responsive(row['URL'])):

                temp.loc[len(temp)] = row
        
        self.stations = temp
    
    def reset_favourites(self):
        """Remove all favourites, I found a list online where all stations were favourite, why?"""

        self.stations['Favourite'] = '0'

        

    

if __name__ == '__main__':

    radio_list = RadioList()
    radio_list.read_file('live_streams.sii')

    radio_list.clean()

    radio_list.write_file('live_streams test.sii')