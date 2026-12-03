import {
    Flame,
    Beef,
    Wheat,
    Droplet,
    Scale,
    ScanLine,
    Utensils,
    CheckCircle,
    Info,
    LoaderCircle
} from "lucide-react";

import {
    getVietnameseFoodName
} from "../utils/foodNames";

import {
    formatNumber
} from "../utils/formatters";

const macros = [
    { key: "protein", label: "Protein", Icon: Beef },
    { key: "carbs", label: "Carbs", Icon: Wheat },
    { key: "fat", label: "Chất béo", Icon: Droplet }
];

function value(n) {
    return n == null || !Number.isFinite(Number(n)) ? "—" : formatNumber(Number(n));
}

export default function NutritionResult({result, loading}) {
    const foods = result?.foods || [];
    const calculated = result?.nutrition_status === "calculated";
    const empty = result?.nutrition_status === "no_food_detected";

    return <section className="panel results-panel" aria-busy={loading}>

    <div className="panel-heading">
        <span className="analysis-eyebrow">
            NUTRITION REPORT
        </span>

        <h2>Kết quả dinh dưỡng</h2>
        <p>Thông tin ước lượng tự động từ hình ảnh món ăn.</p>
    </div>

    {loading || !result || empty ?
        <div className="am-empty" role="status">

            <div className="am-empty-icon">{
                loading ? <LoaderCircle className="am-spin" size={42}/> : <ScanLine size={42}/>}
            </div>

            <h3>
                {loading ? "AI đang phân tích" : empty ? "Không phát hiện món ăn" : "Chưa có kết quả"}
            </h3>

            <p>
                {loading ? "Đang nhận diện và ước lượng khối lượng món ăn." :
                empty ? "Hãy thử ảnh rõ hơn, đủ ánh sáng và nhìn thấy món ăn." : "Tải ảnh hoặc chụp ảnh để khám phá dinh dưỡng bữa ăn."}
            </p>

            {empty &&
                <small>0 món được nhận diện · Không có dữ liệu dinh dưỡng</small>}
        </div> :

        <div className="am-results">
        <div className="am-energy">
            <span><Flame size={22}/> Tổng năng lượng ước tính</span>

            <strong>{calculated ? value(result.total_calories) : "—"}
                <small>kcal</small>
            </strong>

            <span><Scale size={18}/> Khối lượng: {value(result.total_estimated_grams)} g</span>
        </div>

        <div className="am-macros">{macros.map(({key,label,Icon}) => <div key={key} className={'am-macro '+key}><Icon size={22}/>
            <span>{label}</span>
            <strong>{calculated ? value(result['total_'+key]) : "—"} g</strong>
            </div>)}
        </div>

    <div className="am-list-heading">
        <h3>Món ăn nhận diện</h3>
        <span>{foods.length} món</span>
    </div>

    {foods.map((food,index) => <article className="am-food" key={food.food_id ?? index}>

    <div className="am-food-head">
        <div className="am-food-icon">
            <Utensils size={23}/>
        </div>
        <div>
            <h4>{getVietnameseFoodName(food.name)}</h4>
            <small>{value(food.estimated_grams)} g · Tin cậy {value(food.confidence == null ? null : food.confidence*100)}%</small>
        </div>
        <strong>{value(food.nutrition?.calories)} kcal</strong>
    </div>

    {food.nutrition ? <div className="am-food-macros">{macros.map(({key,label})=>
        <div key={key}>
            <small>{label}</small>
            <b>{value(food.nutrition[key])} g</b>
        </div>)}
        </div> : <p>Chưa có dữ liệu dinh dưỡng phù hợp.</p>}
    </article>)}

    {!calculated &&
        <p className="am-note">
            <Info size={18}/>
            Chưa đủ dữ liệu để tính tổng dinh dưỡng.
        </p>}

    <p className="am-note">
        <Info size={18}/>
            Kết quả chỉ mang tính ước lượng, có thể khác với thực tế.
    </p>

    </div>}

    {!loading && result?.saved_to_history &&
        <p className="am-saved">
            <CheckCircle size={18}/>
            Đã lưu vào lịch sử phân tích.
            </p>
    }

    </section>;
}
