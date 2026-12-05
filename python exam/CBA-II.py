import datetime
import functools
import statistics
# Hint: Import functools if needed to fix metadata issues

# 1. DECORATOR FOR AUDIT LOGGING
def audit_logger(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[AUDIT] Running {func.__name__} at {datetime.datetime.now()}")
        result = func(*args, **kwargs)  
        return result
    return wrapper  

@audit_logger
def result(block_name,units,rate):
    total_cost = units * rate
    return {
        "block_name":block_name,
        "total_kwh":units,
        "total_cost":total_cost
    }

# # 2. OOP & DATA STRUCTURES
class EnergySensor:

    def __init__(self, block_name, threshold_kwh):
        self.block_name = block_name
        self.threshold_kwh = threshold_kwh
        self.all_readings= []

    def ingest_data(self, raw_data):
     
        for hour,kwh in raw_data:
            if hour < 0 or hour > 23:
                continue
            if kwh < 0:
                continue  
            self.all_readings.append((hour,kwh))
        
        print(f"Data Sucessfully added for {self.block_name}")


# 3. GENERATOR FOR MEMORY-EFFICIENT STREAMING
def spike_stream(readings, threshold_kwh):
    
    for hour, kwh in readings:
        if kwh > threshold_kwh: 
            yield (hour, kwh)

#INHERITANCE AND CAMPUS AUDIT REPORT
class CampusAuditReport(EnergySensor):
    def __init__(self, block_name, threshold_kwh, tariff_rate=8.5):
        super().__init__(block_name, threshold_kwh)
        self.tariff_rate = tariff_rate

    @audit_logger
    def generate_summary(self):
        
        total_kwh = sum(kwh for hour, kwh in self.all_readings)
        estimated_cost = total_kwh * self.tariff_rate
        spikes = list(
            spike_stream(
                self.all_readings,
                self.threshold_kwh
            )
        )
        peak_kwh = max(
            (kwh for hour, kwh in self.all_readings),
            default = 0
        ) 


        mean_hourly_consumption = (
            statistics.mean(
                [kwh for hour, kwh in self.all_readings]
            )
            if self.all_readings 
            else 0
        )

        report = {
            "block_name": self.block_name,
            "total_kwh":total_kwh,
            "estimated_cost":estimated_cost,
            "spike_count":len(spikes),
            "peak_kwh":peak_kwh,
            "mean_hourly_consumption":mean_hourly_consumption
        }
        return report
        


# --- TEST HARNESS (Do not modify test inputs) ---
if __name__ == "__main__":
    cs_block = CampusAuditReport(
        "Computer Science Block", 
        threshold_kwh=50.0, 
        tariff_rate=9.0
    )
    admin_block = CampusAuditReport(
        "Admin Block", 
        threshold_kwh=30.0
    )

    cs_data = [(0, 42.5), (1, -15.0), (2, 55.0), (25, 60.0), (3, 50.0), (4, 72.0)]
    admin_data = [(0, 20.0), (1, 35.0)]

    cs_block.ingest_data(cs_data)
    admin_block.ingest_data(admin_data)

    # Verify isolation between instances
    assert len(cs_block.all_readings) == 4, f"Expected 4 readings, got {len(cs_block.all_readings)}"

    assert len(admin_block.all_readings) == 2, f"Expected 2 readings, got {len(admin_block.all_readings)}"

    # Verify generator behavior
    stream = spike_stream(
        cs_block.all_readings, 
        cs_block.threshold_kwh
    )

    assert hasattr(stream, '__next__'), "spike_stream must be a generator!"

    assert list(stream) == [(2, 55.0), (4, 72.0)], "Incorrect spike filtering!"

    # Verify decorator metadata preservation & summary output
    assert cs_block.generate_summary.__name__ == "generate_summary", "Decorator broke function metadata!"

    report = cs_block.generate_summary()
    assert isinstance(report, dict) and report.get("total_kwh") == 219.5, "Summary calculation failed!"
    print("All assertions passed! Report:", report)