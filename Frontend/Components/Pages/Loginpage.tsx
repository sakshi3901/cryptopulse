import { useState, ChangeEvent, FormEvent } from "react";
import Cookies from 'js-cookie'

interface FormData {
    email: string;
    password: string;
    confirmPassword: string;
}

export default function LoginPage() {
    const [isLogin, setIsLogin] = useState<boolean>(true);

    const [form, setForm] = useState<FormData>({
        email: "",
        password: "",
        confirmPassword: "",
    });

    const [error, setError] = useState<string>("");
    const [success, setSuccess] = useState<string>("");
    const [loading, setLoading] = useState<boolean>(false);
    const root_url = process.env.NEXT_PUBLIC_ROOT_URL

    const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
        setForm({
            ...form,
            [e.target.name]: e.target.value,
        });

        setError("");
    };


    const validate = () => {
        if (!isLogin && !form.email) {
            return "Email is required";
        }

        if (!isLogin && form.password !== form.confirmPassword) {
            return "Passwords do not match";
        }

        if (form.password.length < 8) {
            return "Password must be at least 8 characters";
        }
    };


    const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
        e.preventDefault();

        const validationError = validate();

        if (validationError) {
            setError(validationError);
            return;
        }

        try {
            const response = await fetch(root_url + `/auth/${isLogin ? "login" : "signup"}`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(form),
            });

            const data = await response.json();

            if (!response.ok) {
                setError("Signup failed");
                throw new Error(data.detail || "Signup failed");
            }

            setLoading(true);
            setError("");
            setSuccess("");

            if (isLogin) {
                setSuccess("Login successful!");
            } else {
                setSuccess("Account created successfully!");
                setForm({
                    email: "",
                    password: "",
                    confirmPassword: "",
                })
            }
            Cookies.set('lt', data.access_token)
            window.location.href = "/home"
        } catch (err: unknown) {
            setError(
                err instanceof Error ? err.message : "Something went wrong"
            )
        }
        finally {
            setLoading(false);
        }
    };


    return (
        <div className="min-h-screen flex items-center justify-center p-5">
            <div className="w-full max-w-md rounded-3xl bg-black/10 backdrop-blur-xl border border-white/20 shadow-2xl p-8 ">

                {/* Header */}
                <div className="text-center mb-8">
                    <h1 className="text-3xl font-bold text-white">
                        {isLogin ? "Welcome Back" : "Create Account"}
                    </h1>

                    <p className="text-gray-400 mt-2">
                        {isLogin ? "Login to continue your journey" : "Join us and start exploring"}
                    </p>
                </div>

                <form onSubmit={handleSubmit} className="flex flex-col gap-5">
                    {/* Email */}

                    <input name="email" value={form.email} onChange={handleChange} type="email" placeholder="Email Address"
                        className="w-full rounded-xl bg-black/40 border border-zinc-700 px-5 py-3 text-white outline-none focus:border-yellow-500 transition "
                    />

                    {/* Password */}
                    <input name="password" value={form.password} onChange={handleChange} type="password" placeholder="Password"
                        className="rounded-xl w-full bg-black/40 border border-zinc-700 px-5 py-3 text-white outline-none focus:border-yellow-500 transition "
                    />

                    {/* Confirm Password */}

                    {!isLogin && (
                        <input name="confirmPassword" value={form.confirmPassword} onChange={handleChange} type="password" placeholder="Confirm Password"
                            className=" w-full rounded-xl bg-black/40 border border-zinc-700 px-5 py-3 text-white outline-none focus:border-yellow-500 transition "
                        />
                    )}

                    {/* Errors */}

                    {error &&
                        <p className="bg-red-500/20 border border-red-500 text-red-300 rounded-lg px-4 py-2 text-sm">
                            {error}
                        </p>
                    }

                    {/* Success */}
                    {success &&
                        <p className="bg-green-500/20 border border-green-500 text-green-300 rounded-lg px-4 py-2 text-sm">
                            {success}
                        </p>
                    }

                    {/* Button */}

                    <button disabled={loading} className="mt-3 w-full rounded-xl bg-[#9333ea] py-3 text-black font-semibold shadow-lg transition-all hover:-translate-y-1 hover:bg-[#BE7CFC] disabled:opacity-50 ">
                        {loading ? "Please wait..." : isLogin ? "Login" : "Create Account"}
                    </button>


                </form>

                {/* Switch */}
                <div className="text-center mt-6 text-gray-400">
                    {isLogin ? "Don't have an account?" : "Already have an account?"}
                    <button
                        onClick={() => {
                            setIsLogin(!isLogin);
                            setError("");
                            setSuccess("");
                            setForm({
                                email: "",
                                password: "",
                                confirmPassword: "",
                            })
                        }}
                        className="ml-2 text-[#BE7CFC] hover:text-[#9333ea] font-semibold "
                    >

                        {isLogin ? "Sign Up" : "Login"}

                    </button>
                </div>
            </div>
        </div>
    );
}